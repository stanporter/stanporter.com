(function () {
  var header = document.querySelector(".site-header");
  if (!header) return;

  function syncHeaderOffset() {
    document.documentElement.style.setProperty(
      "--header-offset",
      header.offsetHeight + 12 + "px"
    );
  }

  syncHeaderOffset();
  window.addEventListener("resize", syncHeaderOffset);
  if (window.ResizeObserver) {
    new ResizeObserver(syncHeaderOffset).observe(header);
  }
})();
