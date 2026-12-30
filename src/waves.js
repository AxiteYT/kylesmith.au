(function motion() {
  const c = document.querySelector("canvas"),
    ctx = c.getContext("2d"),
    btn = document.querySelector("button"),
    mq = matchMedia("(prefers-reduced-motion: reduce)");
  let w,
    h,
    t = 0,
    frame,
    x = 0.5,
    y = 0.5,
    u = 0.5,
    v = 0.5,
    last = 0,
    paused = false;
  function paint() {
    ctx.clearRect(0, 0, w, h);
    let mid = h / 2;
    for (let side of [-1, 1]) {
      let fade = ctx.createLinearGradient(0, 0, w, 0);
      fade.addColorStop(0, "#a07dff");
      fade.addColorStop(0.5, "#9170eb");
      fade.addColorStop(1, "#609fff");
      ctx.strokeStyle = fade;
      for (let i = 0; i < 25; i++) {
        ctx.beginPath();
        ctx.globalAlpha = 0.12 + 0.18 * Math.cos(i * 0.14) ** 2;
        for (let j = 0; j <= 120; j++) {
          let q = j / 120,
            z = side * (q - 0.5),
            a =
              mid +
              side *
                (h * 0.42 +
                  Math.sin(q * 6 + t + side + i * 0.065 + u) * h * 0.085 +
                  Math.cos(q * 9 - t * 0.63 + i * 0.09) * h * 0.038 +
                  (i - 12) * h * 0.006 +
                  (v - 0.5) * h * 0.065);
          if (j) ctx.lineTo(q * w, a);
          else ctx.moveTo(q * w, a);
        }
        ctx.stroke();
      }
    }
  }
  function tick(now) {
    if (now - last > 32) {
      t += Math.min(now - last, 50) * 0.00043;
      last = now;
      u += (x - u) * 0.075;
      v += (y - v) * 0.075;
      paint();
    }
    frame = requestAnimationFrame(tick);
  }
  function resize() {
    w = innerWidth;
    h = innerHeight;
    let d = Math.min(devicePixelRatio, 2);
    c.width = w * d;
    c.height = h * d;
    ctx.setTransform(d, 0, 0, d, 0, 0);
    paint();
  }
  function sync() {
    cancelAnimationFrame(frame);
    btn.hidden = mq.matches;
    btn.textContent = paused ? "▷ Play waves" : "Ⅱ Pause waves";
    if (!paused && !mq.matches && !document.hidden)
      frame = requestAnimationFrame(tick);
  }
  btn.onclick = () => {
    paused = !paused;
    sync();
  };
  addEventListener("pointermove", (e) => {
    x = e.clientX / w;
    y = e.clientY / h;
  });
  addEventListener("resize", resize);
  mq.addEventListener("change", sync);
  document.addEventListener("visibilitychange", sync);
  resize();
  sync();
})();
