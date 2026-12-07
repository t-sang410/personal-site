// Page motion: loader, step-by-step animations (on entering view, on scroll, on hover),
// fade-ins, draggable desktop icons and pop-ups.

type Step = { mx: number; my: number; sx: number; sy: number; op: number; ro: number;
  ti?: number; dt?: number; ea?: string; di?: number; dd?: number; fi?: string };

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- breakpoints (same five layouts as layout.css) ---------- */
function resSuffix(): string[] {
  const w = innerWidth;
  const order = ['-res-320', '-res-414', '-res-640', '-res-960', ''];
  const i = w >= 1200 ? 4 : w >= 960 ? 3 : w >= 640 ? 2 : w >= 414 ? 1 : 0;
  return order.slice(i); // current, then larger ones as fallback
}
function attr(el: Element, name: string): string | null {
  for (const s of resSuffix()) {
    const v = el.getAttribute(`data-animate-${name}${s}`);
    if (v !== null) return v;
  }
  return null;
}
function parseSteps(raw: string | null): Step[] | null {
  if (!raw) return null;
  try {
    return (JSON.parse(raw.replace(/'/g, '"')) as any[]).map((s) => ({
      mx: +s.mx || 0, my: +s.my || 0, sx: s.sx === undefined ? 1 : +s.sx, sy: s.sy === undefined ? 1 : +s.sy,
      op: s.op === undefined ? 1 : +s.op, ro: +s.ro || 0, ti: +s.ti || 0, dt: +s.dt || 0, ea: s.ea,
      di: +s.di || 0, dd: +s.dd || 0, fi: s.fi,
    }));
  } catch { return null; }
}
function frame(s: Step, extraY = 0) {
  return { translate: `${s.mx}px ${s.my + extraY}px`, rotate: `${s.ro}deg`, scale: `${s.sx} ${s.sy}`, opacity: String(s.op) };
}
function apply(el: HTMLElement, s: Step, extraY = 0) {
  const f = frame(s, extraY);
  el.style.translate = f.translate; el.style.rotate = f.rotate; el.style.scale = f.scale; el.style.opacity = f.opacity;
  // an element faded right out (like a gallery photo before it drops in) must not catch hovers or clicks
  el.style.pointerEvents = s.op < 0.05 ? 'none' : '';
}
function lerp(a: Step, b: Step, t: number): Step {
  const m = (x: number, y: number) => x + (y - x) * t;
  return { mx: m(a.mx, b.mx), my: m(a.my, b.my), sx: m(a.sx, b.sx), sy: m(a.sy, b.sy), op: m(a.op, b.op), ro: m(a.ro, b.ro) };
}
// The artboard's CSS zoom (upscaled sections). Scroll distances, delays and offsets are in artboard px,
// so they grow with the zoom, the same as on the reference site.
const zoomOf = (el: Element) => parseFloat(getComputedStyle(el.closest('.ab') || el).zoom) || 1;
function triggerLine(el: Element, zoom: number): number {
  // trg is where in the window the element's top starts the animation: 0 top, 0.5 middle, 1 bottom.
  // The offset moves that line down (a positive offset starts it earlier), as on the reference site.
  const trg = +(attr(el, 'sbs-trg') ?? 1);
  const ofs = +(attr(el, 'sbs-trgofst') ?? 0);
  return trg * innerHeight + ofs * zoom;
}
const absTop = (el: Element) => el.getBoundingClientRect().top + scrollY;

/* ---------- time-based sequences ---------- */
function playSequence(el: HTMLElement, steps: Step[], loop: boolean, reverse = false): Animation | null {
  if (steps.length < 2) return null;
  let total = 0;
  for (const s of steps.slice(1)) total += (s.dt || 0) + (s.ti || 0);
  if (total <= 0) { apply(el, steps[steps.length - 1]); return null; }
  const frames: Keyframe[] = [{ ...frame(steps[0]), offset: 0 }];
  let t = 0;
  let prev = steps[0];
  for (const s of steps.slice(1)) {
    if (s.dt) { t += s.dt; frames.push({ ...frame(prev), offset: Math.min(1, t / total) }); }
    t += s.ti || 0;
    frames.push({ ...frame(s), offset: Math.min(1, t / total), easing: 'ease-in-out' });
    prev = s;
  }
  frames.forEach((f, i) => { if (i > 0 && (f.offset as number) < (frames[i - 1].offset as number)) f.offset = frames[i - 1].offset; });
  const anim = el.animate(frames, { duration: total, iterations: loop ? Infinity : 1, fill: 'forwards', direction: reverse ? 'reverse' : 'normal' });
  return anim;
}

/* ---------- scroll-based sequences ---------- */
type ScrollItem = { el: HTMLElement; steps: Step[]; start: number; zoom: number };
let scrollItems: ScrollItem[] = [];
function measureScroll() {
  for (const it of scrollItems) {
    it.el.style.translate = ''; // measure without our own offset
    it.zoom = zoomOf(it.el);
    it.start = absTop(it.el) - triggerLine(it.el, it.zoom);
  }
  updateScroll();
}
function updateScroll() {
  const y = scrollY;
  for (const { el, steps, start, zoom } of scrollItems) {
    // progress in artboard px; before the trigger it is 0, so steps that take no scroll at all
    // (like "hide, then fade in later") already apply, and the element waits in that state
    let p = Math.max(0, (y - start) / zoom);
    let cur = steps[0];
    let extraY = 0;
    let held = false; // was the previous step pinned? Then it stays pinned through this step's delay
    for (const s of steps.slice(1)) {
      // a "fixed" step pins the element in the window while it plays
      const dd = s.dd || 0, di = s.di || 0, pin = s.fi === 'fixed';
      if (p < dd) { if (held) extraY += p; break; }
      p -= dd;
      if (held) extraY += dd;
      held = pin;
      if (p < di) {
        cur = lerp(cur, s, p / di);
        if (pin) extraY += p;
        break;
      }
      if (pin) extraY += di;
      p -= di;
      cur = s;
    }
    apply(el, cur, extraY);
  }
}

/* ---------- set up animated elements ---------- */
// A plain fade-in style plays on its own once the element is in view, after its delay. When an element
// also has a scroll sequence, the fade-in wins, as on the reference site (the About Me chat bubbles
// appear one after another).
const fadeOnly = (el: HTMLElement) => !!el.dataset.animateStyle &&
  (!el.hasAttribute('data-animate-sbs-opts') || el.getAttribute('data-animate-sbs-event') === 'scroll');
function setupAnimations() {
  // below the desktop layout only elements marked data-animate-mobile="y" animate, as on the reference site
  const mobile = innerWidth < 1200;
  const els = document.querySelectorAll<HTMLElement>('[data-animate-sbs-opts], [data-animate-style]');
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      const el = e.target as HTMLElement;
      io.unobserve(el);
      startIntoView(el);
    }
  }, { rootMargin: '0px 0px -10% 0px' });

  scrollItems = [];
  for (const el of els) {
    if (mobile && el.dataset.animateMobile !== 'y' && !el.closest('#s-loader')) continue;
    const steps = parseSteps(attr(el, 'sbs-opts'));
    const event = el.getAttribute('data-animate-sbs-event');
    if (fadeOnly(el)) {
      if (reduced) continue;
      el.style.opacity = '0';
      io.observe(el);
      continue;
    }
    if (!steps) continue;
    if (reduced) { apply(el, steps[steps.length - 1]); continue; }
    apply(el, steps[0]);
    if (event === 'scroll') scrollItems.push({ el, steps, start: 0, zoom: 1 });
    else if (event === 'hover' || event === 'click') {
      const ids = (el.getAttribute('data-animate-sbs-trgels') || '').split(',').filter(Boolean);
      const triggers = ids.length ? ids.map((id) => document.querySelector(`[data-e="${id}"]`)).filter(Boolean) as HTMLElement[] : [el];
      let anim: Animation | null = null;
      for (const t of triggers) {
        if (event === 'hover') {
          t.addEventListener('mouseenter', () => { anim?.cancel(); anim = playSequence(el, steps, false); });
          t.addEventListener('mouseleave', () => { anim?.cancel(); anim = playSequence(el, steps, false, true); });
        } else {
          t.addEventListener('click', () => { anim?.cancel(); anim = playSequence(el, steps, false); });
        }
      }
    } else {
      io.observe(el);
    }
  }
  measureScroll();
}
function startIntoView(el: HTMLElement) {
  if (fadeOnly(el)) {
    const dur = (+(el.dataset.animateDuration || 1)) * 1000;
    const delay = (+(el.dataset.animateDelay || 0)) * 1000;
    el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: dur, delay, fill: 'forwards' });
    return;
  }
  const steps = parseSteps(attr(el, 'sbs-opts'));
  if (steps) playSequence(el, steps, el.getAttribute('data-animate-sbs-loop') === 'loop');
}

/* ---------- draggable icons ---------- */
function setupDrag() {
  let zTop = 50;
  document.querySelectorAll<HTMLElement>('.drag').forEach((el) => {
    el.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      el.setPointerCapture(e.pointerId);
      el.classList.add('dragging');
      el.style.zIndex = String(++zTop);
      const sx = e.clientX, sy = e.clientY;
      const left = el.offsetLeft, top = el.offsetTop;
      const zoom = parseFloat(getComputedStyle(el.closest('.ab')!).zoom) || 1;
      const move = (ev: PointerEvent) => {
        el.style.left = `${left + (ev.clientX - sx) / zoom}px`;
        el.style.top = `${top + (ev.clientY - sy) / zoom}px`;
      };
      const up = () => {
        el.classList.remove('dragging');
        el.removeEventListener('pointermove', move);
        el.removeEventListener('pointerup', up);
        el.removeEventListener('pointercancel', up);
      };
      el.addEventListener('pointermove', move);
      el.addEventListener('pointerup', up);
      el.addEventListener('pointercancel', up);
    });
  });
}

/* ---------- pop-ups ---------- */
function setupPopups() {
  const open = (id: string) => {
    const p = document.getElementById(id);
    if (!p) return;
    p.classList.add('open');
    document.body.style.overflow = 'hidden';
    p.querySelector<HTMLElement>('.popup-close')?.focus();
  };
  const closeAll = () => {
    document.querySelectorAll('.popup.open').forEach((p) => p.classList.remove('open'));
    document.body.style.overflow = '';
  };
  document.addEventListener('click', (e) => {
    const a = (e.target as Element).closest('a[href], [data-close]');
    if (!a) return;
    if (a.hasAttribute('data-close')) { closeAll(); return; }
    const href = a.getAttribute('href');
    if (href === '#sources') { e.preventDefault(); open('sources-popup'); }
    else if (href === '#menu') { e.preventDefault(); open('menu-popup'); }
    else if (a.closest('.popup')) {
      closeAll();
      const target = href && href.startsWith('#') ? document.getElementById(href.slice(1)) : null;
      if (target) {
        e.preventDefault();
        history.replaceState(null, '', href);
        requestAnimationFrame(() => target.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth' }));
      }
    }
  });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeAll(); });
}

/* ---------- loader ---------- */
function setupLoader() {
  const loader = document.getElementById('s-loader');
  if (!loader) return;
  if (reduced || sessionStorage.getItem('seenLoader')) { loader.classList.add('done'); return; }
  document.documentElement.style.overflow = 'hidden';
  const finish = () => {
    loader.classList.add('done');
    document.documentElement.style.overflow = '';
    sessionStorage.setItem('seenLoader', '1');
    measureScroll();
  };
  const go = () => setTimeout(finish, 3000);
  if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
}

setupLoader();
setupAnimations();
setupDrag();
setupPopups();
addEventListener('scroll', () => requestAnimationFrame(updateScroll), { passive: true });
let rt = 0;
addEventListener('resize', () => { clearTimeout(rt); rt = window.setTimeout(measureScroll, 150); });
addEventListener('load', measureScroll);

/* ---------- demo videos: a clean preview (poster + play button, no player bar) until it plays ----------
   The markup keeps `controls` so the video still works without JavaScript; here they are hidden for the
   preview, shown once it starts, and hidden again when it ends. */
document.querySelectorAll<HTMLElement>('.demo').forEach((wrap) => {
  const video = wrap.querySelector('video');
  const button = wrap.querySelector<HTMLButtonElement>('.demo-play');
  if (!video || !button) return;
  video.controls = false;
  button.addEventListener('click', () => { video.play(); });
  video.addEventListener('play', () => { wrap.classList.add('playing'); video.controls = true; });
  video.addEventListener('ended', () => { wrap.classList.remove('playing'); video.controls = false; video.load(); });
});

/* ---------- menu bar logo: back to the top without reloading ----------
   The link points at #top (which browsers treat as the top of the page) so it still works without
   JavaScript; here it scrolls up (smoothly unless the visitor prefers reduced motion) and keeps the URL clean. */
document.querySelectorAll<HTMLAnchorElement>('[data-to-top]').forEach((a) => {
  a.addEventListener('click', (e) => {
    e.preventDefault();
    window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  });
});
