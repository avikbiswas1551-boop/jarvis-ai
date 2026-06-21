import logging
from livekit.agents import function_tool, RunContext

from langchain_community.tools import DuckDuckGoSearchRun
import os
import smtplib
from email.mime.multipart import MIMEMultipart  
from email.mime.text import MIMEText
from typing import Optional
import httpx
from urllib.parse import quote_plus

@function_tool()
async def get_weather(
    context: RunContext,  #
    city: str) -> str:
    """
    Get current weather using OpenWeatherMap API. Requires OPENWEATHER_API_KEY in .env.
    Returns a short human-readable summary.
    """
    city = (city or "").strip()
    if not city:
        return "No city provided."

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        logging.error("OPENWEATHER_API_KEY missing")
        return "Weather service not configured (OPENWEATHER_API_KEY missing)."

    url_city = quote_plus(city)
    url = f"https://api.openweathermap.org/data/2.5/weather?q={url_city}&appid={api_key}&units=metric"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url)
        if resp.status_code != 200:
            logging.error(f"OpenWeather error {resp.status_code}: {resp.text}")
            return f"Could not retrieve weather for {city} (status {resp.status_code})."

        data = resp.json()
        name = data.get("name", city)
        weather = data.get("weather", [{}])[0].get("description", "No description")
        temp = data.get("main", {}).get("temp")
        feels = data.get("main", {}).get("feels_like")
        humidity = data.get("main", {}).get("humidity")

        parts = [f"{name}: {weather.capitalize()}"]
        if temp is not None:
            parts.append(f"Temp {temp}°C")
        if feels is not None:
            parts.append(f"feels like {feels}°C")
        if humidity is not None:
            parts.append(f"humidity {humidity}%")

        result = ", ".join(parts)
        logging.info(f"Weather for {city}: {result}")
        return result

    except Exception as e:
        logging.error(f"Error retrieving weather for {city}: {e}")
        return f"An error occurred while retrieving weather for {city}." 

@function_tool()
async def search_web(
    context: RunContext,  
    
    query: str) -> str:
    """
    Search the web using DuckDuckGo.
    """
    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."    

@function_tool()    
async def send_email(
    context: RunContext,  # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """
    Send an email through Gmail.
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        message: Email body content
        cc_email: Optional CC email address
    """
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")  # Use App Password, not regular password
        
        if not gmail_user or not gmail_password:
            logging.error("Gmail credentials not found in environment variables")
            return "Email sending failed: Gmail credentials not configured."
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add CC if provided
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable TLS encryption
        server.login(gmail_user, gmail_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text)
        server.quit()
        
        logging.info(f"Email sent successfully to {to_email}")
        return f"Email sent successfully to {to_email}"
        
    except smtplib.SMTPAuthenticationError:
        logging.error("Gmail authentication failed")
        return "Email sending failed: Authentication error. Please check your Gmail credentials."
    except smtplib.SMTPException as e:
        logging.error(f"SMTP error occurred: {e}")
        return f"Email sending failed: SMTP error - {str(e)}"
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return f"An error occurred while sending email: {str(e)}"