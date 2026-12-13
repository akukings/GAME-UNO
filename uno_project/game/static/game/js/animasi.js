// Animasi kartu: terbang melengkung saat dilempar, dan meluncur dari dek saat diambil
const tanpaAnimasi = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

function kotakPemain(i) {
  const el = i === 0 ? document.querySelector(".tangan form")
                     : document.querySelectorAll(".pemain .kipas")[i - 1];
  return el.getBoundingClientRect();
}

function terbang(kartu, dari, ke, { tunda = 0, lama = 650, pudar = false, selesai } = {}) {
  const lebar = kartu.offsetWidth, tinggi = kartu.offsetHeight;
  const salinan = kartu.cloneNode(true);
  salinan.classList.add("terbang");
  salinan.style.visibility = "visible";
  salinan.style.setProperty("--w", lebar + "px");
  salinan.style.left = ke.left + ke.width / 2 - lebar / 2 + "px";
  salinan.style.top = ke.top + ke.height / 2 - tinggi / 2 + "px";
  document.body.appendChild(salinan);

  const x = dari.left + dari.width / 2 - ke.left - ke.width / 2;
  const y = dari.top + dari.height / 2 - ke.top - ke.height / 2;
  const awal = Math.min(1.2, Math.max(0.4, dari.width / lebar));
  const akhir = pudar ? 0.4 : 1;

  const gerak = salinan.animate([
    { transform: `translate(${x}px, ${y}px) scale(${awal}) rotate(-16deg)`, opacity: 1 },
    { transform: `translate(${x * 0.4}px, ${y * 0.4 - 60}px) scale(1.18) rotate(10deg)`, opacity: 1, offset: 0.55 },
    { transform: `translate(0, 0) scale(${akhir}) rotate(0deg)`, opacity: pudar ? 0 : 1 },
  ], { duration: lama, delay: tunda, easing: "cubic-bezier(.3, .7, .25, 1)", fill: "both" });

  gerak.onfinish = gerak.oncancel = () => { salinan.remove(); if (selesai) selesai(); };
}

// daftar: [{tipe: "lempar" | "ambil", pemain, n}], asal: posisi kartu sebelum dilempar
function jalankanGerak(daftar, asal) {
  if (tanpaAnimasi()) return;
  let tunda = 0;
  for (const g of daftar) {
    if (g.tipe === "lempar") {
      const tujuan = document.querySelector(".buangan .teratas .kartu");
      tujuan.style.visibility = "hidden";
      terbang(tujuan, asal || kotakPemain(g.pemain), tujuan.getBoundingClientRect(), {
        selesai: () => {
          tujuan.style.visibility = "";
          tujuan.animate([{ transform: "scale(1.08)" }, { transform: "scale(1)" }], { duration: 180 });
        },
      });
      tunda = 500;
    } else {
      const dek = document.querySelector(".dek .kartu");
      for (let i = 0; i < g.n; i++) {
        terbang(dek, dek.getBoundingClientRect(), kotakPemain(g.pemain),
                { tunda: tunda + i * 150, lama: 600, pudar: true });
      }
    }
  }
}
