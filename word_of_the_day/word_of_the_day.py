import json
import logging
import os
import re
import time
import xml.etree.ElementTree as ET
from datetime import date

import requests

from plugins.base_plugin.base_plugin import BasePlugin

logger = logging.getLogger(__name__)

PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(PLUGIN_DIR, "cache.json")

# Merriam-Webster's public Word of the Day RSS feed. No API key needed.
FEED_URL = "https://www.merriam-webster.com/wotd/feed/rss2"
MW_NS = "{https://www.merriam-webster.com/word-of-the-day}"
ITUNES_NS = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
REQUEST_TIMEOUT = 10
HEADERS = {"User-Agent": "InkyPi-WordOfTheDay/1.0 (personal e-ink display)"}
CACHE_TTL_SECONDS = 3600  # the feed itself asks clients to check at most hourly
MAX_FULL_DEFINITION_CHARS = 220


def _clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def _shorten(text, limit):
    """Trim to whole sentences where possible, else cut at a word boundary."""
    if len(text) <= limit:
        return text
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out = ""
    for s in sentences:
        if len(out) + len(s) + 1 > limit:
            break
        out = f"{out} {s}".strip()
    if out:
        return out
    return text[: limit - 1].rsplit(" ", 1)[0] + "\u2026"


def parse_feed(xml_text):
    """Return the newest Word of the Day from the feed XML as a dict."""
    root = ET.fromstring(xml_text)
    item = root.find("./channel/item")  # newest item is first
    if item is None:
        raise RuntimeError("The Merriam-Webster feed has no entries.")

    word = _clean(item.findtext("title"))
    short_def = _clean(item.findtext(f"{MW_NS}shortdef"))
    summary = item.findtext(f"{ITUNES_NS}summary") or ""

    # The summary is plain text shaped like:
    #   Merriam-Webster's Word of the Day for <date> is: <word>  \PRON\ <pos>
    #   <definition paragraph>
    #
    #   // <example sentence>
    #
    #   [See the entry >](...)
    pronunciation, part_of_speech = "", ""
    header = re.search(r"\bis:\s*(.+?)\s*\\(.+?)\\\s*([^\n]*)", summary)
    if header:
        pronunciation = _clean(header.group(2))
        part_of_speech = _clean(header.group(3))

    full_def, example = "", ""
    body = summary.split("\n", 1)[1] if "\n" in summary else ""
    for block in re.split(r"\n\s*\n", body):
        block = _clean(block)
        if not block:
            continue
        if block.startswith("//") and not example:
            example = block.lstrip("/ ").strip()
        elif block.startswith(("[See the entry", "Examples:", "Did you know?")):
            break
        elif not full_def:
            full_def = block

    if not word:
        raise RuntimeError("Could not read the word from the Merriam-Webster feed.")
    if not short_def and not full_def:
        raise RuntimeError("Could not read the definition from the Merriam-Webster feed.")

    return {
        "word": word,
        "pronunciation": pronunciation,
        "part_of_speech": part_of_speech,
        "short_definition": short_def or full_def,
        "full_definition": full_def or short_def,
        "example": example,
    }


class WordOfTheDay(BasePlugin):

    def generate_settings_template(self):
        template_params = super().generate_settings_template()
        template_params["style_settings"] = True
        return template_params

    # -- cache: avoids hitting the feed on every refresh and survives outages --
    def _read_cache(self):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _write_cache(self, result):
        try:
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump({"fetched_at": time.time(), "result": result}, f)
        except Exception as e:
            logger.warning("Could not write cache: %s", e)

    def _get_word(self):
        cache = self._read_cache()
        cached = cache.get("result")
        if cached and time.time() - cache.get("fetched_at", 0) < CACHE_TTL_SECONDS:
            return cached

        try:
            resp = requests.get(FEED_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            result = parse_feed(resp.content)
        except Exception as e:
            if cached:
                logger.warning("Merriam-Webster feed failed (%s); using cached word.", e)
                return cached
            raise RuntimeError(f"Could not get the Word of the Day from Merriam-Webster: {e}")

        self._write_cache(result)
        return result

    def generate_image(self, settings, device_config):
        show_example = settings.get("show_example", "yes") == "yes"
        show_pronunciation = settings.get("show_pronunciation", "yes") == "yes"
        full_definition = settings.get("definition_style", "short") == "full"

        result = self._get_word()

        if full_definition:
            definition = _shorten(result["full_definition"], MAX_FULL_DEFINITION_CHARS)
        else:
            definition = result["short_definition"]
        if definition:
            definition = definition[0].upper() + definition[1:]

        dimensions = device_config.get_resolution()
        if device_config.get_config("orientation") == "vertical":
            dimensions = dimensions[::-1]

        # Scale the headline so long words still fit on one line.
        word_vw = max(7.0, min(15.0, 88.0 / (len(result["word"]) * 0.55)))

        template_params = {
            "word": result["word"],
            "pronunciation": f"\\{result['pronunciation']}\\" if show_pronunciation and result["pronunciation"] else "",
            "part_of_speech": result["part_of_speech"],
            "definition": definition,
            "definition_size": "full" if full_definition else "short",
            "example": result["example"] if show_example else "",
            "date_label": date.today().strftime("%A, %B %-d"),
            "word_vw": round(word_vw, 1),
            "plugin_settings": settings,
        }

        return self.render_image(
            dimensions, "word_of_the_day.html", "word_of_the_day.css", template_params
        )
