// Right-click menu item that hands a URL to the local yt-dlp (native host
// "org.ombuntu.video_download") along with this browser's cookies for that URL: the clicked
// link, else the embedded frame, else the feed post holding the clicked video (content.js),
// else the page. A <video> usually plays from a blob:/MediaSource URL nothing else can
// fetch, so yt-dlp gets the page the video lives on and finds it there.
const api = globalThis.browser ?? chrome;

api.runtime.onInstalled.addListener(() => {
  api.contextMenus.create({
    id: "video-download",
    title: "Download video (yt-dlp)",
    contexts: ["video", "audio", "link", "page", "frame", "image"],
  });
});

api.contextMenus.onClicked.addListener(async (info, tab) => {
  // Tabs opened before the extension was installed have no content script; use the page then.
  const postUrl = info.linkUrl || info.frameUrl ? null : await api.tabs
    .sendMessage(tab.id, "video-download:post-url", { frameId: info.frameId ?? 0 }).catch(() => null);
  const url = info.linkUrl || info.frameUrl || postUrl || info.pageUrl;
  // Firefox containers keep their own cookies; use the clicked tab's.
  const query = tab?.cookieStoreId ? { url, storeId: tab.cookieStoreId } : { url };
  const cookies = (await api.cookies.getAll(query)).map(
    ({ domain, hostOnly, path, secure, expirationDate, name, value }) =>
      ({ domain, hostOnly, path, secure, expirationDate, name, value }));
  try {
    const reply = await api.runtime.sendNativeMessage("org.ombuntu.video_download", { url, cookies });
    if (!reply?.ok) console.error("video download host:", reply?.error ?? "could not start the download");
  } catch (e) {
    console.error("video download host not reachable (did you run install.sh?):", e);
  }
});
