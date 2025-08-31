import os
import requests
from flask import Flask, render_template, request
from bs4 import BeautifulSoup
from urllib.parse import urljoin

app = Flask(__name__)

# --- SQL Injection Scanner Functions ---
s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"

def get_forms(url):
    soup = BeautifulSoup(s.get(url).content, "html.parser")
    return soup.find_all("form")

def form_details(form):
    details = {}
    action = form.attrs.get("action")
    method = form.attrs.get("method", "get")
    inputs = []
    for input_tag in form.find_all("input"):
        input_type = input_tag.attrs.get("type", "text")
        input_name = input_tag.attrs.get("name")
        input_value = input_tag.attrs.get("value", "")
        inputs.append({"type": input_type, "name": input_name, "value": input_value})
    details['action'] = action
    details['method'] = method
    details['inputs'] = inputs
    return details

def vulnerable(response):
    errors = {
        "quoted string not properly terminated",
        "unclosed quotation mark after the character string",
        "you have an error in your sql syntax"
    }
    for error in errors:
        if error in response.text.lower():
            return True
    return False

def sql_injection_scan(url):
    results = []
    try:
        forms = get_forms(url)
        results.append(f"[+] Detected {len(forms)} forms on {url}.")
        for form in forms:
            details = form_details(form)
            for i in "\"'":
                data = {}
                for input_tag in details["inputs"]:
                    if input_tag["type"] == "hidden" or input_tag["value"]:
                        data[input_tag['name']] = input_tag["value"] + i
                    elif input_tag["type"] != "submit":
                        data[input_tag['name']] = f"test{i}"

                target_url = urljoin(url, details["action"])
                if details["method"].lower() == "post":
                    res = s.post(target_url, data=data)
                else:
                    res = s.get(target_url, params=data)

                if vulnerable(res):
                    results.append(f"[!!!] SQL Injection vulnerability detected on {target_url}")
                    results.append(f"[Payload]: {data}")
                else:
                    results.append(f"[-] No vulnerability detected on {target_url}")
    except Exception as e:
        results.append(f"[Error] {str(e)}")
    return results

# --- Flask Routes ---
@app.route("/", methods=["GET", "POST"])
def home():
    results = []
    if request.method == "POST":
        url = request.form.get("url")
        if url:
            results = sql_injection_scan(url)
    return render_template("index.html", results=results)

# --- Run App ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


