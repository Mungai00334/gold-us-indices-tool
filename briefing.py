"""DeepSeek briefing with local fallback."""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from local_briefing import local_briefing

load_dotenv()


def deepseek_briefing(signals_list, macro):
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        return "[DEEPSEEK_API_KEY not set]\n\n" + local_briefing(signals_list, macro)

    try:
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        macro_clean = {k: v for k, v in macro.items() if isinstance(v, dict)}
        payload = {"macro": macro_clean, "signals": signals_list}
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "Summarise the data factually."},
                {"role": "user", "content": json.dumps(payload, indent=2, default=str)},
            ],
            temperature=0.2,
            max_tokens=500,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"[DeepSeek: {str(e)[:120]}]\n\n" + local_briefing(signals_list, macro)