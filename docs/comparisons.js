// Without JavaScript the recordings are still native, independently playable videos.
"use strict";

(() => {
  const gallery = document.querySelector(".comparisons");
  const clips = [...gallery.querySelectorAll("figure")];
  const list = gallery.querySelector(".clip-list");

  const choices = clips.map((clip) => {
    const link = document.createElement("a");
    link.href = "#" + clip.id;
    const thumbnail = new Image();
    thumbnail.src = clip.querySelector("video").poster;
    thumbnail.alt = "";
    const title = document.createElement("strong");
    title.textContent = clip.dataset.title;
    const duration = document.createElement("small");
    duration.textContent = clip.dataset.duration;
    link.append(thumbnail, title, duration);
    list.append(link);

    link.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      selectClip(clip);
      // Keep a shareable link without jumping past the controls on small screens.
      if (location.protocol !== "file:") history.replaceState(null, "", link.hash);
      clip
        .querySelector("video")
        .play()
        .catch(() => {
          // The native play button remains available if the browser requires another tap.
        });
    });
    return link;
  });

  function selectClip(current) {
    clips.forEach((clip, i) => {
      const video = clip.querySelector("video");
      if (clip !== current && !video.paused) video.pause();
      clip.hidden = clip !== current;
      if (clip === current) choices[i].setAttribute("aria-current", "true");
      else choices[i].removeAttribute("aria-current");
    });
  }

  function linkedClip() {
    // Keep previously shared links pointing to the replacement demonstration.
    if (location.hash === "#spray") {
      if (location.protocol !== "file:") history.replaceState(null, "", "#shoulder");
      gallery.scrollIntoView();
      return document.getElementById("shoulder");
    }
    return clips.find((clip) => "#" + clip.id === location.hash);
  }

  selectClip(linkedClip() || clips[0]);
  window.addEventListener("hashchange", () => {
    const clip = linkedClip();
    if (!clip) return;
    selectClip(clip);
    gallery.scrollIntoView();
  });
})();
