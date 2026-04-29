import csv
import time
import re
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import xmltodict
import xml.etree.ElementTree as ET
import json
from typing import Any, Dict, List, Optional
import pandas as pd

GHL_LEADS = "Export_Contacts_GHL.csv"
Vel_APPT = "Vel_Appts.csv"

GHL_API_URL_ = "https://services.leadconnectorhq.com/calendars/events/appointments"


GHL_HEADERS = {
  'Content-Type': 'application/json',
  'Accept': 'application/json',
  'Version': '2021-04-15',
  'Authorization': 'Bearer pit-fb0c1452-f28e-4dd4-a780-c01284ed311b'
}


# Name of the CSV column that contains the lead ID
PHONE_COLUMN = "PhoneSource"

# Delay between requests to avoid rate limits
REQUEST_DELAY_SECONDS = 0.5

# Timeout for each request
REQUEST_TIMEOUT_SECONDS = 300

# Retry HTTP request if the first request returns an Attr error
MAX_RETRIES = 1

#get lead id from csv file export GHL
def get_lead_id_from_ghl_export(phone_number): #TO DO: TRYING TO GET THE LEAD ID DATA!!!!! _ REQUEST ARE NOT BEING SENT
  
    # df = pd.read_csv(GHL_LEADS)
    
    # result = df[df["Phone"] == '1' + phone_number].iloc[0]

    # # if result.empty:
    # #     return None
    # print(phone_number)
    # print(result)
    # exit()

    # return str(result["Contact Id"].iloc[0]).strip()
    for chunk in pd.read_csv(GHL_LEADS, chunksize=50000,dtype=str, encoding="utf-8-sig"):
        print(type(chunk["Phone"]))
        print(chunk["Phone"])
        exit()
        result = chunk[chunk["Phone"] == "1" + phone_number]
        
        if not result.empty:
            print('not empty')
            print(result.iloc[0])
            exit()
            exit()
            break
    print(result)
    exit()

def read_appointments_csv(file_path: str) -> List[Dict[str, str]]:
    with open(file_path, mode="r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        raise ValueError("Input CSV is empty.")

    if PHONE_COLUMN not in rows[0]:
        raise ValueError(f"Column '{PHONE_COLUMN}' not found in input CSV.")

    return rows
    

def safe_get(data: Dict[str, Any], path: List[str], default: Any = "") -> Any:
    """
    Safely get nested values from a dictionary.
    Example:
        safe_get(response_json, ["lead", "firstName"])
    """
    current = data
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
        if current is None:
            return default
    return current

def xml_to_dict(element):
    return {
        element.tag: {
            **({child.tag: xml_to_dict(child) for child in element} if list(element) else {}),
            **({"text": element.text.strip()} if element.text and element.text.strip() else {})
        }
    }

def get_calendar_id(agent_name):
    agents = {
        'Kimberly Arroyo': 'FuGkknXwxn4AixtI7E8a',
        'Andy House': 'zeMLZ9QHI9Z59lehyf93',
        'Joshua Gellman': 'z8eijrIHqp1xCcfGWTDY',
        'Kristina Faulkner':'kKNkDBeyf1tSHrP5XAts',
        'Michael Pierpont':'QKPtZxaivoK7OE0UI568',
        'Amanda Kurgas':'QVgLdkiJwH8PLJE4YpMw'
    }

    return agents[agent_name]

def get_location_id(agent): # Everyone is under the same Sub Account - 2LZWlp0GNZvHub8BgdsY
    locations = {
        'Kimberly Arroyo': '2LZWlp0GNZvHub8BgdsY',
        'Andy House': '2LZWlp0GNZvHub8BgdsY',
        'Joshua Gellman': '2LZWlp0GNZvHub8BgdsY',
        'Michael Pierpont':'2LZWlp0GNZvHub8BgdsY',
        'Amanda Kurgas':'2LZWlp0GNZvHub8BgdsY'
    }

    return locations[agent]

def get_user_id(agent):
    users = {
        'Kimberly Arroyo': 'LJra2nwpKKgH1cnCGJjY',
        'Andy House': 'LjoCvqxHL3YmCEWLoRIr',
        'Joshua Gellman': 'IcAIgmOUzJeajpHR3dkJ',
        'Michael Pierpont':'CGtB9zeXuFtvjDr0XPdl',
        'Amanda Kurgas':'FZmeaebiqC3TLZ5Z0e31'
    }

    return users[agent]

def format_date(date_time):
    dt = datetime.strptime(date_time, "%m/%d/%Y %H:%M")

    # Add timezone (Eastern)
    dt = dt.replace(tzinfo=ZoneInfo("America/New_York"))

    # Convert to ISO format
    formatted = dt.isoformat()

    return formatted


def get_api_payload(apt, ghl_lead_id):

    user_id = get_user_id(apt['Agent'])
    calendar_id = get_calendar_id(apt['Agent']) 
    location_id = get_location_id(apt['Agent'])


    dt = datetime.fromisoformat(format_date(apt['LogDate']))
    end_time = dt + timedelta(minutes=15)
  
    return {
        "title": apt['Title'],
        "meetingLocationType": "custom",
        "meetingLocationId": "custom_0",
        "overrideLocationConfig": bool(1),
        "appointmentStatus": "confirmed",
        "assignedUserId": user_id,
        "description": apt['Descr'],
        "address": "Phone",
        "ignoreDateRange": bool(0),
        "toNotify": bool(0),
        "ignoreFreeSlotValidation": bool(1),
        "calendarId": calendar_id, #Required
        "locationId": location_id, #Required
        "contactId": ghl_lead_id, #Required
        "startTime": format_date(apt['LogDate']), #Required
        "endTime": end_time.isoformat()
        }


def api_create_appointment(session: requests.Session, lead_id: str, payload) -> Dict[str, Any]:
    """
    Call the API to create an Appointment in GHL.
    Adjust this mapping to match your API request.
    """

    print('Sending API req')   
    print(payload)
    exit()
    response = session.post(GHL_API_URL_.format(ghl_lead_id=lead_id), json=payload, headers=GHL_HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
    print(response.status_code)
    exit()
    if response.status_code == 201:
        print("Sucessfully Created Appointment for " + lead_id)
    elif response.status_code == 400:
        print("Bad Req...")
        write_missed_lead_id_to_log([payload]) 
    elif response.status_code == 401:
        print("Terrible Req...")
        write_missed_lead_id_to_log([payload])
  

def write_missed_lead_id_to_log(api_response):
    with open("ApptsVelToGHL/error_log.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
    
        writer.writerow([api_response[0]['title'], api_response[0]['contactId'], api_response[0]['description']])
        f.flush()

def main() -> None:
    input_rows = read_appointments_csv(Vel_APPT)
    output_rows: List[Dict[str, Any]] = []
    # is output rows exactly whats going to be added to the file
   

    with requests.Session() as session:
        for index, row in enumerate(input_rows, start=1):

            try: 
                ghl_lead_id = get_lead_id_from_ghl_export(row['PhoneDestination'])

                active_agents = ['Kimberly Arroyo','Andy House','Joshua Gellman','Michael Pierpont','Amanda Kurgas']

                if row['Agent'] in active_agents:
                    appointment = get_api_payload(row, ghl_lead_id)
                    
                    api_create_appointment(session, ghl_lead_id, appointment)

          
                
                            

            except requests.HTTPError as e:
                write_missed_lead_id_to_log(ghl_lead_id)
                print(f"[{index}/{len(input_rows)}] HTTP error for lead_id {ghl_lead_id}: {e}")
                write_missed_lead_id_to_log(ghl_lead_id)
                output_rows.append({
                    "lead_id": ghl_lead_id,
                    "first_name": "",
                    "last_name": "",
                    "email": "",
                    "phone": "",
                    "status": f"HTTP_ERROR: {e}",
                })

            except requests.RequestException as e:
                write_missed_lead_id_to_log(ghl_lead_id)
                print(f"[{index}/{len(input_rows)}] Request failed for lead_id {ghl_lead_id}: {e}")
                output_rows.append({
                    "lead_id": ghl_lead_id,
                    "first_name": "",
                    "last_name": "",
                    "email": "",
                    "phone": "",
                    "status": f"REQUEST_ERROR: {e}",
                })

            except ValueError as e:
                print(f"[{index}/{len(input_rows)}] JSON parse error for lead_id {ghl_lead_id}: {e}")
                output_rows.append({
                    "lead_id": ghl_lead_id,
                    "first_name": "",
                    "last_name": "",
                    "email": "",
                    "phone": "",
                    "status": f"PARSE_ERROR: {e}",
                })

            except AttributeError as e:
                print(f"Attribute error: {e}" + ' ' + ghl_lead_id)
                print("Waiting 1 min to retry API request...")
                time.sleep(60)
                    
                
                

            time.sleep(REQUEST_DELAY_SECONDS)


if __name__ == "__main__":
    main()