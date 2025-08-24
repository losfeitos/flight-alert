import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
from amadeus import Client, ResponseError

# Configura tus credenciales de Amadeus
amadeus = Client(
    client_id="U0G8772mAFzj7bVwYUJuckBilq6UQrZe",
    client_secret="k0y6FUTOCOlJoMux"
)

# Parámetros de búsqueda
ORIGIN = "MVD"
DESTINATION = "MNL"
MAX_PRICE = 2000
EMAIL_FROM = "juan@outlook.com"
EMAIL_TO = "juan@outlook.com"
EMAIL_PASS = "wpcwtmkhqsnypvbh"  # Usa una contraseña de aplicación si es Gmail

def generar_link_google_flights(origin, destination, departure, return_date):
    return f"https://www.google.com/flights?hl=es#flt={origin}.{destination}.{departure}*{destination}.{origin}.{return_date}"

def buscar_vuelos(origin, destination, departure, return_date, adults=1):
    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origin,
            destinationLocationCode=destination,
            departureDate=departure,
            returnDate=return_date,
            adults=adults,
            currencyCode="USD",
            max=20
        )
        vuelos = []
        for offer in response.data:
            price = float(offer['price']['grandTotal'])
            if price < MAX_PRICE:
                itineraries = offer['itineraries']
                vuelos.append({
                    "price": price,
                    "departure": departure,
                    "return": return_date,
                    "link": generar_link_google_flights(origin, destination, departure, return_date)
                })
        return vuelos
    except ResponseError as error:
        print(error)
        return []

def enviar_email(vuelos):
    cuerpo = "✈️ Se encontraron vuelos por debajo de $2000:\n\n"
    for vuelo in vuelos:
        cuerpo += f"- {vuelo['departure']} → {vuelo['return']} | ${vuelo['price']} | {vuelo['link']}\n"

    msg = MIMEText(cuerpo)
    msg["Subject"] = "Alerta de vuelos baratos"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO

    with smtplib.SMTP("smtp.office365.com", 587) as server:
        server.starttls()
        server.login(EMAIL_FROM, EMAIL_PASS)
        server.send_message(msg)

if __name__ == "__main__":
    departure = (datetime.today() + timedelta(days=30)).strftime("%Y-%m-%d")
    return_date = (datetime.today() + timedelta(days=45)).strftime("%Y-%m-%d")
    vuelos_baratos = buscar_vuelos(ORIGIN, DESTINATION, departure, return_date)
    if vuelos_baratos:
        enviar_email(vuelos_baratos)
