// Teasers that are videos (_includes/preview_video.liquid). A click enlarges them, the way medium-zoom does it for pictures.
(() => {
  const phone = window.matchMedia("(max-width: 575.98px)");
  const motion = { duration: 300, easing: "cubic-bezier(0.2, 0, 0.2, 1)", fill: "both" };

  const start = (video) =>
    video.play().catch((error) => {
      // An iPhone in Low Power Mode, for one, does not let a video start by itself.
      if (error.name !== "NotAllowedError") return;
      const image = new Image();
      image.className = video.className;
      image.alt = video.getAttribute("aria-label");
      image.src = video.dataset.image;
      image.style.width = "100%";
      video.replaceWith(image);
      window.medium_zoom?.attach(image);
    });

  const enlarge = (small) => {
    const overlay = document.createElement("div");
    overlay.className = "preview-video-overlay";
    document.body.append(overlay);

    // as large as fits between the navbar and the footer
    const ratio = small.width / small.height;
    const width = Math.min(overlay.clientWidth, 0.84 * overlay.clientHeight * ratio, 1920);
    const height = width / ratio;
    const left = (overlay.clientWidth - width) / 2;
    const top = (overlay.clientHeight - height) / 2;
    const besideTheText = () => {
      const box = small.getBoundingClientRect();
      return `translate(${box.left - left}px, ${box.top - top}px) scale(${box.width / width}, ${box.height / height})`;
    };

    // the picture it is showing stands in until the larger file has arrived
    const still = document.createElement("canvas");
    still.width = small.videoWidth;
    still.height = small.videoHeight;
    still.getContext("2d").drawImage(small, 0, 0);

    const large = document.createElement("video");
    const sharpEnough = small.videoWidth >= 0.9 * width * window.devicePixelRatio;
    const src = `${sharpEnough ? small.currentSrc : small.dataset.large}#t=${small.currentTime}`;
    Object.assign(large, { muted: true, loop: true, autoplay: true, playsInline: true, poster: still.toDataURL("image/jpeg", 0.9), src });
    Object.assign(large.style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` });
    overlay.append(large);

    small.pause();
    small.style.visibility = "hidden";
    overlay.animate({ backgroundColor: ["transparent", getComputedStyle(overlay).backgroundColor] }, motion);
    large.animate({ transform: [besideTheText(), "none"] }, motion);

    const opened = new AbortController();
    const scrolled = window.scrollY;
    const close = async () => {
      opened.abort();
      if (large.readyState > 1) small.currentTime = large.currentTime;
      start(small);
      overlay.animate({ backgroundColor: "transparent" }, motion);
      await large.animate({ transform: besideTheText() }, motion).finished;
      small.style.visibility = "";
      overlay.remove();
    };
    const whileOpen = { signal: opened.signal };
    overlay.addEventListener("click", close, whileOpen);
    window.addEventListener("scroll", () => Math.abs(window.scrollY - scrolled) > 40 && close(), whileOpen);
    window.addEventListener("resize", close, whileOpen);
    document.addEventListener("keydown", (event) => event.key === "Escape" && close(), whileOpen);
  };

  // A video is loaded and plays only while it is less than a screen away.
  const near = new IntersectionObserver(
    (videos) => videos.forEach(({ target, isIntersecting }) => (isIntersecting ? start(target) : target.pause())),
    { rootMargin: "100% 0px" }
  );

  document.querySelectorAll("video.preview").forEach((video) => {
    near.observe(video);
    video.addEventListener("click", () => video.videoWidth && enlarge(video));
    phone.addEventListener("change", () => {
      video.load();
      near.unobserve(video);
      near.observe(video);
    });
  });
})();
