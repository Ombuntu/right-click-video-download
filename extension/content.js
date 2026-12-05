// Remembers what was right-clicked, so the menu can download the post a video belongs to.
// In a feed (X, Mastodon and the like) a video is not a link and the page is the whole
// timeline; the post's own page is the URL yt-dlp understands, and feeds link each post's
// timestamp to it.
let clicked = null;
document.addEventListener("contextmenu", (e) => { clicked = e.target; }, true);

(globalThis.browser ?? chrome).runtime.onMessage.addListener((msg, _sender, reply) => {
  if (msg !== "video-download:post-url") return;
  for (let n = clicked; n && n !== document.body; n = n.parentElement) {
    if (n.matches("article, [role=article]")) {
      const time = n.querySelector("a[href] time");
      if (time) return reply(time.closest("a").href);
    }
  }
  reply(null);
});
