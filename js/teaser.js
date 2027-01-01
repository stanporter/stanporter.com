(function () {
  var STORAGE_KEY = "stanporter-teaser-variant";
  var VARIANTS = {
    A: {
      src: "/media/dust-hold-teaser-a.mp4",
      poster: "/media/dust-hold-teaser-a.jpg"
    },
    B: {
      src: "/media/dust-hold-teaser-b.mp4",
      poster: "/media/dust-hold-teaser-b.jpg"
    }
  };

  function readStored() {
    try {
      var value = window.localStorage.getItem(STORAGE_KEY);
      if (value === "A" || value === "B") return value;
    } catch (err) {
      return null;
    }
    return null;
  }

  function writeStored(variant) {
    try {
      window.localStorage.setItem(STORAGE_KEY, variant);
    } catch (err) {
      /* Private mode can block storage; the visit still gets a variant. */
    }
  }

  function forcedVariant() {
    var params = new URLSearchParams(window.location.search);
    var raw = (params.get("teaser") || "").trim().toLowerCase();
    if (raw === "a") return "A";
    if (raw === "b") return "B";
    return null;
  }

  function randomVariant() {
    if (window.crypto && window.crypto.getRandomValues) {
      var buf = new Uint32Array(1);
      window.crypto.getRandomValues(buf);
      return buf[0] % 2 === 0 ? "A" : "B";
    }
    return Math.random() < 0.5 ? "A" : "B";
  }

  function resolveVariant() {
    var forced = forcedVariant();
    if (forced) {
      writeStored(forced);
      return forced;
    }
    var stored = readStored();
    if (stored) return stored;
    var assigned = randomVariant();
    writeStored(assigned);
    return assigned;
  }

  function applyVariant(variant) {
    var spec = VARIANTS[variant] || VARIANTS.A;
    document.documentElement.setAttribute("data-teaser-variant", variant);

    document.querySelectorAll("[data-teaser-player]").forEach(function (player) {
      var video = player.querySelector("video");
      if (!video) return;
      if (video.getAttribute("data-variant") === variant && video.getAttribute("src") === spec.src) {
        return;
      }
      video.querySelectorAll("source").forEach(function (source) {
        source.remove();
      });
      video.setAttribute("data-variant", variant);
      video.setAttribute("poster", spec.poster);
      video.setAttribute("src", spec.src);
      video.load();
    });

    document.querySelectorAll("[data-mailerlite-form]").forEach(function (slot) {
      slot.setAttribute("data-teaser-variant", variant);
    });

    document.querySelectorAll('input[name="teaser_variant"]').forEach(function (input) {
      input.value = variant;
    });
  }

  function bindPlayers() {
    document.querySelectorAll(".teaser-block").forEach(function (player) {
      var video = player.querySelector("video");
      var button = player.querySelector("[data-teaser-play]");
      if (!video || !button) return;

      function showButton() {
        button.hidden = false;
        player.classList.remove("is-playing");
      }

      function hideButton() {
        button.hidden = true;
        player.classList.add("is-playing");
      }

      button.addEventListener("click", function () {
        video.muted = false;
        var playAttempt = video.play();
        if (playAttempt && typeof playAttempt.then === "function") {
          playAttempt.then(hideButton).catch(function () {
            showButton();
          });
        } else {
          hideButton();
        }
      });

      video.addEventListener("play", hideButton);
      video.addEventListener("pause", function () {
        if (video.ended) return;
        showButton();
      });
      video.addEventListener("ended", showButton);
    });
  }

  document.documentElement.classList.add("js");
  var variant = resolveVariant();
  document.documentElement.setAttribute("data-teaser-variant", variant);

  function start() {
    applyVariant(variant);
    bindPlayers();
    document.documentElement.classList.add("teaser-ready");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
