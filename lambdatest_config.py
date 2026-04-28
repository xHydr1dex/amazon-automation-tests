import json
import urllib.parse


def get_lt_cdp_url(username: str, access_key: str) -> str:
    caps = {
        "browserName": "Chrome",
        "browserVersion": "latest",
        "LT:Options": {
            "username": username,
            "accessKey": access_key,
            "platformName": "Windows 10",
            "build": "Amazon Automation Tests",
            "name": "Cart Tests",
            "project": "amazon-automation-tests",
            "w3c": True,
        },
    }
    encoded = urllib.parse.quote(json.dumps(caps))
    return f"wss://cdp.lambdatest.com/playwright?capabilities={encoded}"
