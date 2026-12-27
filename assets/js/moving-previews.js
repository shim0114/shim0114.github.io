// A moving teaser (_includes/moving_preview.liquid) stands still until it comes near the screen. Only then is the moving
// file loaded, so that opening the page does not wait for teasers further down.
document.addEventListener("DOMContentLoaded", () => {
  const teasers = document.querySelectorAll("picture > img[data-src]");
  const play = (img) => {
    const small = img.parentElement.querySelector("source[data-srcset]");
    if (small) small.srcset = small.dataset.srcset;
    img.src = img.dataset.src;
  };
  if (!("IntersectionObserver" in window)) {
    teasers.forEach(play);
    return;
  }
  const near = new IntersectionObserver(
    (entries) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;
        near.unobserve(target);
        play(target);
      }
    },
    { rootMargin: "300px" }
  );
  teasers.forEach((img) => near.observe(img));
});
