/* Malchetra Group: small, dependency-free enhancements. */
(function () {
    'use strict';

    var toggle = document.querySelector('[data-menu-toggle]');
    var menu = document.querySelector('[data-mobile-menu]');
    var label = document.querySelector('[data-menu-label]');
    var desktopQuery = window.matchMedia('(min-width: 1024px)');
    var mobileQuery = window.matchMedia('(max-width: 1023px)');
    var philosophyMobileQuery = window.matchMedia('(max-width: 719px)');
    var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var philosophyStory = document.querySelector('[data-principles-story]');
    var animatePrinciples = Boolean(philosophyStory && philosophyMobileQuery.matches && !reduceMotion);
    var story = document.querySelector('[data-scroll-story]');
    var animateScrollStory = Boolean(story && mobileQuery.matches && !reduceMotion);

    /* Show the brand loader for two seconds on the first homepage visit in this tab. */
    var loader = document.querySelector('[data-site-loader]');
    if (loader) {
        var loaderSeenKey = 'malchetra-start-loader-seen';
        if (window.sessionStorage.getItem(loaderSeenKey)) {
            loader.classList.add('is-hidden');
        } else {
            window.sessionStorage.setItem(loaderSeenKey, 'true');
            window.setTimeout(function () {
                loader.classList.add('is-hidden');
            }, 2000);
        }
    }

    /* Mobile menu */
    function setMenu(open) {
        if (!toggle || !menu) { return; }
        toggle.setAttribute('aria-expanded', String(open));
        menu.hidden = !open;
        document.body.classList.toggle('is-locked', open);
        if (label) { label.textContent = open ? 'Close' : 'Menu'; }
    }

    if (toggle && menu) {
        toggle.addEventListener('click', function () {
            setMenu(toggle.getAttribute('aria-expanded') !== 'true');
        });

        menu.addEventListener('click', function (event) {
            if (event.target === menu) {
                setMenu(false);
                return;
            }
            if (event.target.closest('a')) { setMenu(false); }
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
                setMenu(false);
                toggle.focus();
            }
        });

        desktopQuery.addEventListener('change', function (event) {
            if (event.matches) { setMenu(false); }
        });
    }

    /* Gentle scroll reveal */
    var revealSelector = '.reveal';
    if (animateScrollStory) { revealSelector += ':not([data-scroll-copy])'; }
    if (animatePrinciples) { revealSelector += ':not(.principle)'; }
    var revealItems = document.querySelectorAll(revealSelector);
    if (!('IntersectionObserver' in window) || reduceMotion) {
        revealItems.forEach(function (item) { item.classList.add('is-visible'); });
    } else {
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

        revealItems.forEach(function (item) { observer.observe(item); });
    }

    /* Pin the group mark and reveal its story as it grows on mobile. */
    if (animateScrollStory) {
        var visual = story.querySelector('[data-scroll-visual]');
        var mark = story.querySelector('[data-story-mark]');
        var copy = story.querySelector('[data-scroll-copy]');
        var storyFrame = 0;
        story.classList.add('is-scroll-story');

        function clamp(value, min, max) {
            return Math.max(min, Math.min(max, value));
        }

        function updateScrollStory() {
            storyFrame = 0;
            var bounds = story.getBoundingClientRect();
            var viewportHeight = window.innerHeight;
            var scrollRange = Math.max(bounds.height - viewportHeight, 1);
            var progress = clamp(-bounds.top / scrollRange, 0, 1);
            var expansion = clamp(progress / 0.82, 0, 1);
            var reveal = clamp((progress - 0.14) / 0.5, 0, 1);
            var startHeight = viewportHeight * 0.64;
            var markStart = Math.min(window.innerWidth * 0.48, 190);
            var markEnd = Math.min(window.innerWidth * 0.72, 460);

            if (visual) {
                visual.style.setProperty('--story-visual-width',
                    (window.innerWidth * 0.64 + (window.innerWidth - window.innerWidth * 0.64) * expansion) + 'px');
                visual.style.setProperty('--story-visual-height',
                    (startHeight + (viewportHeight - startHeight) * expansion) + 'px');
                visual.style.setProperty('--story-visual-radius', (18 * (1 - expansion)) + 'px');
            }
            if (mark) {
                mark.style.setProperty('--story-mark-width',
                    (markStart + (markEnd - markStart) * expansion) + 'px');
                mark.style.opacity = (1 - reveal * 0.92).toFixed(3);
            }
            if (copy) {
                copy.style.setProperty('--story-copy-opacity', (0.08 + reveal * 0.92).toFixed(3));
                copy.style.setProperty('--story-copy-offset', (72 * (1 - reveal)) + 'px');
            }
        }

        function requestScrollStory() {
            if (!storyFrame) { storyFrame = window.requestAnimationFrame(updateScrollStory); }
        }

        window.addEventListener('scroll', requestScrollStory, { passive: true });
        window.addEventListener('resize', requestScrollStory);
        updateScrollStory();
    }

    /* Unstack the philosophy cards into a centered grid as the section scrolls. */
    if (animatePrinciples) {
        var principles = philosophyStory.querySelector('.principles');
        var principleCards = Array.prototype.slice.call(principles.querySelectorAll('.principle'));
        var principleOffsets = [];
        var principlesFrame = 0;
        philosophyStory.classList.add('is-card-story');

        function clampPrinciples(value, min, max) {
            return Math.max(min, Math.min(max, value));
        }

        function updatePrinciplesStory() {
            principlesFrame = 0;
            var bounds = philosophyStory.getBoundingClientRect();
            var scrollRange = Math.max(bounds.height - window.innerHeight, 1);
            var progress = clampPrinciples(-bounds.top / scrollRange, 0, 1);
            var revealProgress = clampPrinciples(progress / 0.78, 0, 1);

            principleCards.forEach(function (card, index) {
                var cardProgress = clampPrinciples((revealProgress - index * 0.075) / 0.34, 0, 1);
                var offset = principleOffsets[index];
                var remaining = 1 - cardProgress;
                var scale = 0.9 + cardProgress * 0.1;
                card.style.transform = 'translate3d(' + (offset.x * remaining) + 'px, ' +
                    (offset.y * remaining) + 'px, 0) scale(' + scale + ')';
                card.style.opacity = '1';
                card.style.zIndex = String(principleCards.length - index);
            });
        }

        function measurePrincipleStack() {
            principleCards.forEach(function (card) {
                card.style.transform = 'none';
            });

            var listBounds = principles.getBoundingClientRect();
            var centerX = listBounds.left + listBounds.width / 2;
            var centerY = listBounds.top + listBounds.height / 2;
            var middleIndex = (principleCards.length - 1) / 2;

            principleOffsets = principleCards.map(function (card, index) {
                var bounds = card.getBoundingClientRect();
                return {
                    x: centerX - (bounds.left + bounds.width / 2) + (index - middleIndex) * 3,
                    y: centerY - (bounds.top + bounds.height / 2) + (index - middleIndex) * 5
                };
            });
            updatePrinciplesStory();
        }

        function requestPrinciplesStory() {
            if (!principlesFrame) {
                principlesFrame = window.requestAnimationFrame(updatePrinciplesStory);
            }
        }

        window.addEventListener('scroll', requestPrinciplesStory, { passive: true });
        window.addEventListener('resize', measurePrincipleStack);
        measurePrincipleStack();
    }

    /* Contact form: prevent double submits, move focus to the first error */
    var form = document.querySelector('[data-contact-form]');
    if (form) {
        var submit = form.querySelector('[data-submit]');
        form.addEventListener('submit', function () {
            if (submit) {
                submit.disabled = true;
                var text = submit.querySelector('span');
                if (text) { text.textContent = 'Sending\u2026'; }
            }
        });

        var firstError = form.querySelector('.field--error .field__control');
        if (firstError) { firstError.focus(); }
    }
})();
