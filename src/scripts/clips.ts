/** The objects in the work section. Each clip begins and ends on the still image
 * underneath it, so it can play, replay or fail to play without a jump. */
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const replay = new WeakMap<Element, () => void>();

  const watch = new IntersectionObserver(
    (entries) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;
        watch.unobserve(target);
        replay.get(target)?.();
      }
    },
    { threshold: 0.7 },
  );

  for (const act of document.querySelectorAll<HTMLElement>("[data-clip]")) {
    const video = document.createElement("video");
    video.muted = true;
    video.playsInline = true;
    video.preload = "none";
    video.src = act.dataset.clip!;
    video.setAttribute("aria-hidden", "true");
    video.addEventListener("playing", () => act.classList.add("playing"));
    act.append(video);

    const play = () => {
      if (!video.paused && !video.ended) return;
      video.currentTime = 0;
      video.play().catch(() => {}); // blocked autoplay leaves the still
    };
    replay.set(act, play);
    watch.observe(act);
    act.addEventListener("click", play);
    act.addEventListener("pointerenter", (e) => {
      if (e.pointerType === "mouse") play();
    });
  }
}
