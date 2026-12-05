// Right-click menu item that hands the clicked link, embedded frame or page to the local
// yt-dlp (native host "org.ombuntu.video_download") along with this browser's cookies for
// that URL. A <video> usually plays from a blob:/MediaSource URL nothing else can fetch, so
// the page (or the embed's frame) is what yt-dlp gets; it knows how to find the video there.
const api = globalThis.browser ?? chrome;

api.runtime.onInstalled.addListener(() => {
  api.contextMenus.create({
    id: "video-download",
    title: "Download video (yt-dlp)",
    contexts: ["video", "audio", "link", "page", "frame", "image"],
  });
});

api.contextMenus.onClicked.addListener(async (info, tab) => {
  const url = info.linkUrl || info.frameUrl || info.pageUrl;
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
