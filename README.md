# InkyPi-Word-Of-The-Day

*InkyPi-Word-Of-The-Day* is a plugin for [InkyPi](https://github.com/fatihak/InkyPi) that shows Merriam-Webster's Word of the Day, with its pronunciation, definition and an example sentence.

## How it works

- **Source:** Merriam-Webster's public Word of the Day RSS feed (`https://www.merriam-webster.com/wotd/feed/rss2`). No API key is needed.
- **No filtering:** the plugin shows whatever word Merriam-Webster publishes that day. The words are written for a general adult audience, so they are often advanced.
- **Caching:** the feed is checked at most once an hour. The last word is kept, so a dropped Wi-Fi connection shows that word instead of an error.
- **Settings:** short or full definition, and show or hide the pronunciation and the example sentence.

## Installation

### Manual install (copy to the device)

1. Copy the inner `word_of_the_day` folder into InkyPi's plugins folder on the Pi:
   ```
   sudo cp -r ~/Downloads/InkyPi-Word-Of-The-Day/word_of_the_day /usr/local/inkypi/src/plugins/
   ```
2. Restart InkyPi:
   ```
   sudo systemctl restart inkypi.service
   ```
3. In the web UI, open **Word of the Day** under Plugins, click **Update Now**, then add it to a playlist.

See `INSTALL.md` for details and troubleshooting.

### Install from GitHub (optional)

If you publish this repo, replace `gatheraroundfolks` in `word_of_the_day/plugin-info.json` and install with:

```
inkypi plugin install word_of_the_day https://github.com/gatheraroundfolks/InkyPi-Word-Of-The-Day
```

### Uninstall

```
inkypi plugin uninstall word_of_the_day
```

or delete `/usr/local/inkypi/src/plugins/word_of_the_day` and restart the service.

## Attribution

Word, pronunciation and definition content belongs to Merriam-Webster and is credited on the display. The feed is intended for personal reading; check Merriam-Webster's terms before redistributing it.

## License

MIT (plugin code only)
