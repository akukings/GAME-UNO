let timerCpu, sibuk = false;

function jadwalkanCpu() {
  clearTimeout(timerCpu);
  const form = document.getElementById("form-cpu");
  if (form) timerCpu = setTimeout(() => form.requestSubmit(), 1500);
}

document.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (sibuk) return;
  sibuk = true;
  clearTimeout(timerCpu);

  const form = e.target, tombol = e.submitter;
  const alamat = tombol?.getAttribute("formaction") || form.getAttribute("action");
  const kartu = tombol?.matches(".pilih") ? tombol.querySelector(".kartu") : null;
  const asal = kartu?.getBoundingClientRect();

  try {
    const jawab = await fetch(alamat, { method: "POST", body: new FormData(form, tombol) });
    if (!jawab.ok) throw new Error(jawab.status);
    const baru = new DOMParser().parseFromString(await jawab.text(), "text/html");
    document.body.className = baru.body.className;
    document.body.innerHTML = baru.body.innerHTML;
    const data = document.getElementById("data-gerak");
    if (data) jalankanGerak(JSON.parse(data.textContent), asal);
    jadwalkanCpu();
  } catch {
    location.reload();
  } finally {
    sibuk = false;
  }
});

jadwalkanCpu();
