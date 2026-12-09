/* Lori Burke Rahm memorial site — small, dependency-free enhancements.
   Everything essential works without JavaScript. */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Sticky header hairline after scrolling */
  var header = document.querySelector(".site-header");
  function onScroll() {
    if (header) {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* Gentle fades for section content */
  var sections = document.querySelectorAll(".section .wrap, .condolences .wrap");
  if (!reduceMotion && "IntersectionObserver" in window) {
    var revealObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObserver.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.05 }
    );

    sections.forEach(function (section) {
      section.classList.add("reveal");
      revealObserver.observe(section);
    });
  }

  /* Highlight the current section in the anchor navigation */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll(".site-nav a"));
  var navTargets = navLinks
    .map(function (link) {
      var id = link.getAttribute("href");
      return id && id.charAt(0) === "#" ? document.querySelector(id) : null;
    })
    .filter(Boolean);

  if ("IntersectionObserver" in window && navTargets.length) {
    var navObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          navLinks.forEach(function (link) {
            var current = link.getAttribute("href") === "#" + entry.target.id;
            if (current) {
              link.setAttribute("aria-current", "true");
            } else {
              link.removeAttribute("aria-current");
            }
          });
        });
      },
      { rootMargin: "-45% 0px -50% 0px", threshold: 0 }
    );
    navTargets.forEach(function (target) {
      navObserver.observe(target);
    });
  }

  /* Copy Venmo handles */
  var copyButtons = document.querySelectorAll(".copy-button");
  var status = document.querySelector(".copy-status");

  function announce(message) {
    if (!status) return;
    status.textContent = message;
    window.setTimeout(function () {
      if (status.textContent === message) status.textContent = "";
    }, 4000);
  }

  function legacyCopy(text) {
    var field = document.createElement("textarea");
    field.value = text;
    field.setAttribute("readonly", "");
    field.style.position = "fixed";
    field.style.top = "-1000px";
    document.body.appendChild(field);
    field.select();
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (error) {
      ok = false;
    }
    document.body.removeChild(field);
    return ok;
  }

  copyButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var text = button.getAttribute("data-copy") || "";
      var done = function () {
        button.textContent = "Copied";
        announce(text + " copied to your clipboard.");
        window.setTimeout(function () {
          button.textContent = "Copy";
        }, 2400);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {
          if (legacyCopy(text)) done();
          else announce("Could not copy automatically. Please select the handle and copy it.");
        });
      } else if (legacyCopy(text)) {
        done();
      } else {
        announce("Could not copy automatically. Please select the handle and copy it.");
      }
    });
  });

  /* Photo lightbox */
  var photoButtons = Array.prototype.slice.call(document.querySelectorAll(".photo-button"));
  var dialog = document.getElementById("lightbox");

  if (dialog && photoButtons.length) {
    var dialogImage = dialog.querySelector(".lightbox-image");
    var dialogCaption = dialog.querySelector(".lightbox-caption");
    var closeButton = dialog.querySelector(".lightbox-close");
    var prevButton = dialog.querySelector(".lightbox-prev");
    var nextButton = dialog.querySelector(".lightbox-next");
    var current = 0;
    var lastFocused = null;

    function photoData(index) {
      var button = photoButtons[index];
      var image = button.querySelector("img");
      var figure = button.closest(".photo");
      var caption = figure ? figure.querySelector("figcaption") : null;
      return {
        src: image.getAttribute("src"),
        alt: image.getAttribute("alt") || "",
        caption: caption ? caption.textContent.trim() : ""
      };
    }

    function show(index) {
      current = (index + photoButtons.length) % photoButtons.length;
      var photo = photoData(current);
      dialogImage.src = photo.src;
      dialogImage.alt = photo.alt;
      dialogCaption.textContent = photo.caption;
      dialogCaption.hidden = !photo.caption;
      var multiple = photoButtons.length > 1;
      prevButton.hidden = !multiple;
      nextButton.hidden = !multiple;
    }

    function open(index) {
      lastFocused = document.activeElement;
      show(index);
      if (typeof dialog.showModal === "function") {
        dialog.showModal();
      } else {
        dialog.setAttribute("open", "");
      }
      closeButton.focus();
      document.body.style.overflow = "hidden";
    }

    function close() {
      if (typeof dialog.close === "function") {
        dialog.close();
      } else {
        dialog.removeAttribute("open");
      }
      document.body.style.overflow = "";
      if (lastFocused && lastFocused.focus) lastFocused.focus();
    }

    photoButtons.forEach(function (button, index) {
      button.addEventListener("click", function () {
        open(index);
      });
    });

    closeButton.addEventListener("click", close);
    prevButton.addEventListener("click", function () {
      show(current - 1);
    });
    nextButton.addEventListener("click", function () {
      show(current + 1);
    });

    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) close();
    });

    dialog.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        event.preventDefault();
        close();
      } else if (event.key === "ArrowLeft") {
        show(current - 1);
      } else if (event.key === "ArrowRight") {
        show(current + 1);
      }
    });

    dialog.addEventListener("close", function () {
      document.body.style.overflow = "";
    });
  }

  /* Year-by-year Google Photos wall */
  var photoWall = document.querySelector("[data-photo-wall]");
  if (photoWall) {
    var photoGrid = document.getElementById("photo-wall-grid");
    var photoStatus = document.getElementById("photo-status");
    var photoMore = document.querySelector("[data-photo-more]");
    var yearTabs = Array.prototype.slice.call(document.querySelectorAll(".year-tab"));
    var initialCount = parseInt(photoWall.getAttribute("data-initial-count"), 10) || 12;
    var pageSize = parseInt(photoWall.getAttribute("data-page-size"), 10) || 24;
    var currentYear = photoWall.getAttribute("data-year") || "";
    var initialTotal = parseInt(photoWall.getAttribute("data-total"), 10) || photoGrid.children.length;
    var albumData = null;
    var albumPromise = null;
    var currentPhotos = [];
    var shown = photoGrid.children.length;

    function escapeHtml(value) {
      return String(value)
        .replace(/&/g, "&amp;")
        .replace(/"/g, "&quot;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
    }

    function twoDigits(number) {
      return number < 10 ? "0" + number : String(number);
    }

    function tileMarkup(photo, index) {
      var number = index + 1;
      var alt = "Photograph " + number + " from " + photo.year;
      return (
        '<li class="photo-item">' +
        '<a class="photo-link" href="' + escapeHtml(photo.href) + '" target="_blank" rel="noopener" ' +
        'aria-label="Open photograph ' + number + " from " + escapeHtml(photo.year) + ' in Google Photos (opens in a new tab)">' +
        '<span class="photo-frame"><img src="' + escapeHtml(photo.thumb) + '" alt="' + escapeHtml(alt) + '" ' +
        'width="' + photo.w + '" height="' + photo.h + '" loading="lazy" decoding="async" referrerpolicy="no-referrer"></span>' +
        '<span class="photo-meta"><span class="photo-number" aria-hidden="true">' + twoDigits(number) + "</span>" +
        '<span class="photo-open" aria-hidden="true">Open <span class="photo-arrow">\u2197</span></span></span>' +
        '<span class="sr-only"> (opens in a new tab)</span></a></li>'
      );
    }

    function photosForYear(year) {
      return albumData.filter(function (photo) {
        return photo.year === year;
      });
    }

    function updateStatus(year, total) {
      if (!photoStatus) return;
      if (total === 1) {
        photoStatus.textContent = "The photograph from " + year + " is shown.";
      } else if (shown >= total) {
        photoStatus.textContent =
          "All " + total + " photographs from " + year + " are shown.";
      } else {
        photoStatus.textContent =
          "Showing " + shown + " of " + total + " photographs from " + year + ".";
      }
    }

    function updateMoreButton(total) {
      if (!photoMore) return;
      var remaining = total - shown;
      if (remaining > 0) {
        photoMore.hidden = false;
        var moreCount = Math.min(pageSize, remaining);
        photoMore.textContent =
          "Show " + moreCount + " more photograph" + (moreCount === 1 ? "" : "s");
      } else {
        photoMore.hidden = true;
      }
    }

    function renderYear(year, photos, reset) {
      currentYear = year;
      currentPhotos = photos;
      if (reset) {
        photoGrid.innerHTML = "";
        shown = 0;
      }
      var next = photos.slice(shown, shown + (reset ? initialCount : pageSize));
      var markup = next.map(function (photo, index) {
        return tileMarkup(photo, shown + index);
      }).join("");
      if (markup) photoGrid.insertAdjacentHTML("beforeend", markup);
      shown += next.length;
      photoGrid.setAttribute("aria-label", "Photographs from " + year);
      photoWall.setAttribute("data-year", year);
      photoWall.setAttribute("aria-busy", "false");
      updateStatus(year, photos.length);
      updateMoreButton(photos.length);
    }

    function setActiveYear(button) {
      yearTabs.forEach(function (tab) {
        tab.setAttribute("aria-pressed", tab === button ? "true" : "false");
      });
    }

    function loadAlbum() {
      if (!albumPromise) {
        albumPromise = fetch("assets/data/album.json")
          .then(function (response) {
            if (!response.ok) throw new Error("HTTP " + response.status);
            return response.json();
          })
          .then(function (data) {
            albumData = data.photos || [];
            return albumData;
          });
      }
      return albumPromise;
    }

    function showError() {
      if (photoStatus) {
        photoStatus.textContent =
          "The photographs could not be loaded. Please use the album link below.";
      }
      photoWall.setAttribute("aria-busy", "false");
    }

    function selectYear(button) {
      var year = button.getAttribute("data-year");
      setActiveYear(button);
      if (year === currentYear && albumData && photoGrid.children.length) return;
      photoWall.setAttribute("aria-busy", "true");
      if (albumData) {
        renderYear(year, photosForYear(year), true);
        return;
      }
      if (photoStatus) photoStatus.textContent = "Loading photographs from " + year + "\u2026";
      loadAlbum().then(function () {
        renderYear(year, photosForYear(year), true);
      }).catch(showError);
    }

    yearTabs.forEach(function (button) {
      button.addEventListener("click", function () {
        selectYear(button);
      });
    });

    if (photoMore) {
      photoMore.addEventListener("click", function () {
        if (albumData) {
          if (!currentPhotos.length) currentPhotos = photosForYear(currentYear);
          renderYear(currentYear, currentPhotos, false);
          return;
        }
        photoWall.setAttribute("aria-busy", "true");
        loadAlbum().then(function () {
          currentPhotos = photosForYear(currentYear);
          shown = photoGrid.children.length;
          renderYear(currentYear, currentPhotos, false);
        }).catch(showError);
      });
    }

    if ("IntersectionObserver" in window) {
      var albumObserver = new IntersectionObserver(
        function (entries) {
          if (entries[0].isIntersecting) {
            loadAlbum().catch(function () {});
            albumObserver.disconnect();
          }
        },
        { rootMargin: "600px 0px" }
      );
      albumObserver.observe(photoWall);
    } else {
      loadAlbum().catch(function () {});
    }

    /* The initial grid is already in the HTML; keep the initial count coherent. */
    shown = photoGrid.children.length;
    updateStatus(currentYear, initialTotal);
    updateMoreButton(initialTotal);
  }
})();
