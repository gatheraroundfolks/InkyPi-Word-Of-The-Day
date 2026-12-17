# Installing the Word of the Day plugin on InkyPi (manual copy)

Tested layout for: Raspberry Pi + Pimoroni Inky Impression 7.3" (800x480).

## 1. Copy the plugin folder to the Pi

Upload the whole `InkyPi-Word-Of-The-Day` folder (for example with FileZilla) to `/home/admin/Downloads/` on the Pi.

## 2. Find the plugins folder

```
ls -d /usr/local/inkypi/src/plugins ~/InkyPi/src/plugins
```

Use the `/usr/local/inkypi/...` path if it exists.

## 3. Copy the inner folder into it

```
sudo cp -r ~/Downloads/InkyPi-Word-Of-The-Day/word_of_the_day /usr/local/inkypi/src/plugins/
```

Copy the inner `word_of_the_day` folder only, and keep that exact name (it must match the `id` in `plugin-info.json`).

Check the result:

```
ls /usr/local/inkypi/src/plugins/word_of_the_day
```

You should see `plugin-info.json`, `word_of_the_day.py`, `settings.html`, `icon.png` and `render/`.

## 4. Restart InkyPi

```
sudo systemctl restart inkypi.service
```

## 5. Add it to your display

1. Open the InkyPi web UI in a browser on your network.
2. Under **Plugins**, click **Word of the Day**.
3. Choose your settings and click **Update Now** to test it.
4. Click **Add to Playlist** to refresh it on a schedule.

## Updating the plugin

Re-copy the folder over the old one and restart:

```
sudo cp -r ~/Downloads/InkyPi-Word-Of-The-Day/word_of_the_day /usr/local/inkypi/src/plugins/
sudo systemctl restart inkypi.service
```

## Removing the plugin

```
sudo rm -rf /usr/local/inkypi/src/plugins/word_of_the_day
sudo systemctl restart inkypi.service
```

Remove any playlist entry for it in the web UI too.

## Troubleshooting

- **Plugin not in the web UI:** check `plugin-info.json` sits directly inside `.../plugins/word_of_the_day/`, restart the service, and refresh the page.
- **"Could not get the Word of the Day from Merriam-Webster":** check the Pi has internet access. Test it with `curl -I https://www.merriam-webster.com/wotd/feed/rss2`.
- **Stale word:** the plugin checks the feed at most once an hour. Delete `cache.json` in the plugin folder to force a fresh fetch.
- **Logs:** `journalctl -u inkypi.service -n 50 --no-pager`
