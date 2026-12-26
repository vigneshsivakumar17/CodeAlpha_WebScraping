
import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin, urlparse
import os

url=input("Enter website URL: ").strip()

if not url.startswith(("http://","https://")):
    url="https://"+url

parsed_url=urlparse(url)

if not parsed_url.netloc:
    print("Invalid website URL!")
    exit()

headers={
    "User-Agent":"Mozilla/5.0"
}

try:
    response=requests.get(url,headers=headers,timeout=20)
    response.raise_for_status()

    soup=BeautifulSoup(response.text,"html.parser")

    print("\nWebsite connected successfully!")

    
    title=soup.title.get_text(strip=True) if soup.title else ""

    
    meta=soup.find("meta",attrs={"name":"description"})
    description=meta.get("content","") if meta else ""

    
    headings=[]
    for tag in soup.find_all(["h1","h2","h3"]):
        headings.append({
            "Tag":tag.name,
            "Heading":tag.get_text(" ",strip=True)
        })

    
    paragraphs=[]
    for tag in soup.find_all("p"):
        text=tag.get_text(" ",strip=True)
        if text:
            paragraphs.append({"Paragraph":text})

    
    links=[]
    for tag in soup.find_all("a",href=True):
        link=urljoin(url,tag["href"])
        link_text=tag.get_text(" ",strip=True)
        link_type="Internal" if urlparse(link).netloc==parsed_url.netloc else "External"

        links.append({
            "Link Text":link_text,
            "URL":link,
            "Type":link_type
        })

    
    images=[]
    for tag in soup.find_all("img"):
        image_url=urljoin(url,tag.get("src",""))
        alt_text=tag.get("alt","")

        if tag.get("src"):
            images.append({
                "Image URL":image_url,
                "Alt Text":alt_text
            })

    
    tables=[]
    for table_no,table in enumerate(soup.find_all("table"),start=1):
        for row_no,row in enumerate(table.find_all("tr"),start=1):
            cells=[cell.get_text(" ",strip=True) for cell in row.find_all(["th","td"])]

            if cells:
                tables.append({
                    "Table Number":table_no,
                    "Row Number":row_no,
                    "Data":" | ".join(cells)
                })

    
    lists=[]
    for list_tag in soup.find_all(["ul","ol"]):
        for item in list_tag.find_all("li",recursive=False):
            item_text=item.get_text(" ",strip=True)

            if item_text:
                lists.append({
                    "List Type":list_tag.name,
                    "Item":item_text
                })

    
    os.makedirs("data",exist_ok=True)

    
    pd.DataFrame([{
        "Website URL":url,
        "Title":title,
        "Meta Description":description
    }]).to_csv("data/website_info.csv",index=False)

    
    pd.DataFrame(headings,columns=["Tag","Heading"]).to_csv("data/headings.csv",index=False)
    pd.DataFrame(paragraphs,columns=["Paragraph"]).to_csv("data/paragraphs.csv",index=False)
    pd.DataFrame(links,columns=["Link Text","URL","Type"]).to_csv("data/links.csv",index=False)
    pd.DataFrame(images,columns=["Image URL","Alt Text"]).to_csv("data/images.csv",index=False)
    pd.DataFrame(tables,columns=["Table Number","Row Number","Data"]).to_csv("data/tables.csv",index=False)
    pd.DataFrame(lists,columns=["List Type","Item"]).to_csv("data/lists.csv",index=False)

    print("\nScraping completed successfully!")
    print("\nWebsite Title:",title)
    print("Headings:",len(headings))
    print("Paragraphs:",len(paragraphs))
    print("Links:",len(links))
    print("Images:",len(images))
    print("Table Rows:",len(tables))
    print("List Items:",len(lists))

    print("\nAll CSV files saved inside the data folder.")

except requests.exceptions.RequestException as error:
    print("\nWebsite connection failed:",error)

except Exception as error:
    print("\nAn error occurred:",error)
