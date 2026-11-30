# -*- coding: utf-8 -*-
"""
Bale Bot Service for PiranCenter (@piran_63_bot)
================================================
IMPORTANT NOTICE:
This bot is permanently deployed and hosted on Cloudflare Workers Serverless Edge:
Webhook URL: https://pirancenter.shahramsade87.workers.dev/api/bale/webhook

It runs 24/7 in the cloud without requiring this computer to be on.
DO NOT run deleteWebhook, as it will disrupt 24/7 cloud operation.
"""

import json
import urllib.request

BOT_TOKEN = "1795615891:W_f9xi8LMLJp9_jwHNE9Erxp84YfGiDcd7w"
BASE_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"

def check_cloud_status():
    req = urllib.request.Request(f"{BASE_URL}/getWebhookInfo")
    with urllib.request.urlopen(req) as resp:
        info = json.loads(resp.read().decode('utf-8'))
        print("Bale Cloud Webhook Status:")
        print(json.dumps(info, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    check_cloud_status()
