# Right-click Video Download

A Firefox and Chrome extension that adds **Download video (yt-dlp)** to the right-click menu.
Right-click a video, a link to one, or the page it is on, and your local
[yt-dlp](https://github.com/yt-dlp/yt-dlp) downloads it into your Videos folder, using the
browser's own cookies for that site, so videos you can only watch when signed in download too.

Made for [Ombuntu](https://github.com/Ombuntu/Ombuntu); works on any Linux desktop with a
systemd user session.

## How it works

A browser extension cannot run programs, so there are two parts:

- **`extension/`**: the menu item. On click it picks a URL: the link you right-clicked;
  else the embedded frame the video is in; else, for a video in a feed (X, Mastodon and
  similar), the post it belongs to, found from the link on the post's timestamp; else the
  page. It collects the browser's cookies for that URL and sends both to the helper through
  the browser's native messaging.
- **`video_download_host.py`**: the helper the browser starts. It writes the cookies to a
  private temporary `cookies.txt` (mode 0600), starts yt-dlp as a background systemd user unit
  (so closing the browser does not stop the download), deletes the cookie file when yt-dlp
  finishes, and shows a desktop notification: *Downloading*, then *Downloaded* or
  *Download failed* with yt-dlp's error.

Only the cookies for the site you clicked are passed, and only to the helper on your machine.

The page URL is used rather than the `<video>` element's source because most sites play
video from a `blob:` URL that nothing outside the page can fetch; yt-dlp finds the video
on the page instead. Only that one video is downloaded, never the whole playlist it is in.

## Requirements

- `yt-dlp`, with a JavaScript runtime for YouTube (deno is the default): the simplest is
  `pipx install 'yt-dlp[default]'` plus [deno](https://deno.com). Keep yt-dlp up to date
  (`pipx upgrade yt-dlp`); sites change and old versions stop working.
- `ffmpeg`, to merge separate video and audio streams.
- `python3`, `systemd-run` and `notify-send` (on Ubuntu: `libnotify-bin`).
- Firefox 121 or newer (the snap works), or Chrome, Chromium, Brave, Edge or Vivaldi.

## Install

```bash
git clone https://github.com/Ombuntu/right-click-video-download.git ~/.local/share/right-click-video-download
~/.local/share/right-click-video-download/install.sh
```

`install.sh` registers the helper with Firefox and with each Chromium-family browser that has
a profile in `~/.config`. It points them at the clone, so `git pull` updates the helper; run
it again after installing another browser or pulling an update. It also packs the extension
into `right-click-video-download.xpi` for Firefox.

Then load the extension:

- **Chrome, Chromium, Brave, Edge, Vivaldi:** open `chrome://extensions`, turn on
  **Developer mode**, click **Load unpacked** and choose the `extension` folder. Its ID must be
  `gjldmedfngjdhepknoeibnbbobefipnk` (the `key` in the manifest fixes it); the helper only
  answers that ID.
- **Firefox:** open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on**
  and choose `right-click-video-download.xpi` (not `manifest.json`: the snap and Flatpak
  builds receive only the file you pick, so the scripts beside the manifest never arrive and
  the menu item is missing). Firefox warns that `key` is an unexpected property; that field
  is Chrome's, and Firefox ignores it. Release Firefox only keeps signed extensions across
  restarts; to keep it, sign it as an unlisted add-on on
  [addons.mozilla.org](https://addons.mozilla.org/developers/) (free and automatic, for
  example with `npx web-ext sign --channel unlisted` in the `extension` folder) and install
  the signed `.xpi`.

## Use

Right-click and choose **Download video (yt-dlp)**. Downloads are saved as
`Title [id].ext` in your Videos folder (`xdg-user-dir VIDEOS`).

Tabs that were open before the extension was installed or updated still send the page URL
for videos in a feed (the whole timeline, which yt-dlp cannot use); reload them once.

Some players, YouTube's among them, replace the browser's menu with their own when you
right-click the video itself. Right-click next to the player or on a video's thumbnail link
instead, or in Firefox hold **Shift** while right-clicking.

Logs: `journalctl --user -u 'video-download-*'`

## Uninstall

Remove the extension from the browser, then:

```bash
~/.local/share/right-click-video-download/install.sh --uninstall
rm -rf ~/.local/share/right-click-video-download
```

## Test

`python3 test_host.py` checks the cookie file format and the native messaging framing,
without a browser, network or systemd.

## License

MIT
