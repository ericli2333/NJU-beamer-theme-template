(() => {
  const slides = [...document.querySelectorAll("#deck > .slide[id]")];
  if (!slides.length) return;

  const controls = document.querySelector(".controls");
  const previous = document.querySelector("#previous");
  const next = document.querySelector("#next");
  const fullscreen = document.querySelector("#fullscreen");
  const outline = document.querySelector("#outline");
  const outlineButton = document.querySelector("#outline-button");
  const links = document.querySelector("#outline-links");
  const counter = document.querySelector("#page");
  let index = 0;
  let lastChapter;
  let list;

  const outlineLinks = slides.map((slide, position) => {
    const group = slide.dataset.chapter;
    if (!list || group !== lastChapter) {
      if (group) {
        const heading = document.createElement("h3");
        heading.textContent = group;
        links.append(heading);
      }
      list = document.createElement("ol");
      list.start = position + 1;
      links.append(list);
      lastChapter = group;
    }
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = "#" + slide.id;
    link.textContent = slide.querySelector("h1, h2")?.textContent.trim() || slide.id;
    item.append(link);
    list.append(item);
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      outline.close();
      go(position);
    });
    return link;
  });

  function show(position) {
    index = position;
    slides.forEach((slide, i) => {
      slide.hidden = i !== index;
      if (i === index) outlineLinks[i].setAttribute("aria-current", "page");
      else outlineLinks[i].removeAttribute("aria-current");
    });
    counter.value = (index + 1) + " / " + slides.length;
    previous.disabled = index === 0;
    next.disabled = index === slides.length - 1;
    window.scrollTo(0, 0);
  }

  function go(position) {
    if (position < 0 || position >= slides.length || position === index) return;
    history.pushState(null, "", "#" + slides[position].id);
    show(position);
  }

  function followHash() {
    const position = slides.findIndex((slide) => "#" + slide.id === location.hash);
    show(Math.max(0, position));
  }

  previous.addEventListener("click", () => go(index - 1));
  next.addEventListener("click", () => go(index + 1));
  outlineButton.hidden = !outline.showModal;
  outlineButton.addEventListener("click", () => outline.showModal());
  fullscreen.hidden = !document.fullscreenEnabled;
  async function toggleFullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      // An embedded or inactive document may not enter fullscreen.
    }
  }
  fullscreen.addEventListener("click", toggleFullscreen);
  document.addEventListener("fullscreenchange", () => {
    fullscreen.textContent = document.fullscreenElement ? "Exit full screen" : "Full screen";
    fullscreen.setAttribute("aria-label", fullscreen.textContent);
  });
  window.addEventListener("hashchange", followHash);
  document.addEventListener("keydown", (event) => {
    if (outline.open || event.defaultPrevented || event.altKey || event.ctrlKey ||
        event.metaKey || event.shiftKey ||
        event.target.closest("input, textarea, select, [contenteditable]")) return;
    if (event.key === " " && event.target.closest("a, button")) return;
    switch (event.key) {
      case "ArrowLeft": case "PageUp": go(index - 1); break;
      case "ArrowRight": case "PageDown": case " ": go(index + 1); break;
      case "Home": go(0); break;
      case "End": go(slides.length - 1); break;
      case "o": case "O": if (outline.showModal) outline.showModal(); break;
      case "f": case "F": if (document.fullscreenEnabled) toggleFullscreen(); break;
      default: return;
    }
    event.preventDefault();
  });
  followHash();
  document.body.classList.add("is-presenting");
  controls.hidden = false;
})();
