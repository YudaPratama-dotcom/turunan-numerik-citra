// Frontend Logic for Turunan Numerik 2D & Deteksi Objek

// Image state
let activeImageBase64 = null;
let currentDatasetId = "kaggle_coins";
let activeInspectPoint = null; // [x, y]

document.addEventListener("DOMContentLoaded", async () => {
  await initDatasetButtons();
  initImageHandlers();
  
  // Muat default dataset koin
  selectDataset("kaggle_coins");

  // Tombol proses deteksi
  document.getElementById("btn-process-image").addEventListener("click", () => {
    processImage(activeInspectPoint);
  });

  // Slider threshold
  const slider = document.getElementById("threshold-slider");
  const sliderVal = document.getElementById("threshold-val-display");
  slider.addEventListener("input", () => {
    sliderVal.textContent = parseFloat(slider.value).toFixed(1);
  });
  slider.addEventListener("change", () => {
    processImage(activeInspectPoint);
  });

  // Dropdown metode
  document.getElementById("img-method-select").addEventListener("change", () => {
    processImage(activeInspectPoint);
  });
});

// ==========================================
// DATASET PRESETS & GAMBAR 2D
// ==========================================
async function initDatasetButtons() {
  const container = document.getElementById("dataset-buttons-container");
  try {
    const res = await fetch("/api/dataset_list");
    const json = await res.json();
    if (json.status === "success") {
      container.innerHTML = "";
      json.datasets.forEach((ds) => {
        const btn = document.createElement("button");
        btn.className = `dataset-btn p-2 rounded-xl text-left border transition text-xs flex flex-col justify-between ${
          ds.id === currentDatasetId 
            ? "border-indigo-600 bg-indigo-50/80 text-indigo-900 font-bold shadow-xs" 
            : "border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700"
        }`;
        btn.setAttribute("data-id", ds.id);

        let iconTag = '<i class="fa-solid fa-shapes text-indigo-500 mb-1"></i>';
        if (ds.id.includes("coin")) iconTag = '<i class="fa-solid fa-coins text-amber-500 mb-1"></i>';
        else if (ds.id.includes("blood") || ds.id.includes("cell")) iconTag = '<i class="fa-solid fa-bacteria text-rose-500 mb-1"></i>';
        else if (ds.id.includes("rice")) iconTag = '<i class="fa-solid fa-wheat-awn text-emerald-500 mb-1"></i>';
        else if (ds.id.includes("bottle")) iconTag = '<i class="fa-solid fa-wine-bottle text-indigo-500 mb-1"></i>';

        btn.innerHTML = `
          ${iconTag}
          <span class="truncate font-medium text-[11px] block">${ds.name.split(":")[1] || ds.name}</span>
          <span class="text-[9px] uppercase tracking-wider text-slate-400 mt-0.5">${ds.type}</span>
        `;

        btn.addEventListener("click", () => {
          selectDataset(ds.id);
        });

        container.appendChild(btn);
      });
    }
  } catch (err) {
    console.error("Gagal mengambil daftar dataset:", err);
  }
}

async function selectDataset(datasetId) {
  currentDatasetId = datasetId;
  activeImageBase64 = null;
  activeInspectPoint = null;

  // Perbarui styling tombol aktif
  document.querySelectorAll(".dataset-btn").forEach(btn => {
    if (btn.getAttribute("data-id") === datasetId) {
      btn.className = "dataset-btn p-2 rounded-xl text-left border transition text-xs flex flex-col justify-between border-indigo-600 bg-indigo-50/80 text-indigo-900 font-bold shadow-xs";
    } else {
      btn.className = "dataset-btn p-2 rounded-xl text-left border transition text-xs flex flex-col justify-between border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700";
    }
  });

  document.getElementById("upload-label").textContent = "Unggah Gambar Sendiri (JPG/PNG)...";
  document.getElementById("label-active-inspect").textContent = "(Otomatis Deteksi Tepi)";

  try {
    const res = await fetch(`/api/dataset_image/${datasetId}`);
    const json = await res.json();
    if (json.status === "success") {
      activeImageBase64 = json.image;
      document.getElementById("img-view-original").src = activeImageBase64;
      await processImage();
    }
  } catch (err) {
    console.error("Gagal memuat dataset image:", err);
  }
}

function initImageHandlers() {
  const fileInput = document.getElementById("img-upload-input");
  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (file) {
      document.getElementById("upload-label").textContent = `File: ${file.name}`;
      currentDatasetId = null;
      activeInspectPoint = null;

      document.querySelectorAll(".dataset-btn").forEach(btn => {
        btn.className = "dataset-btn p-2 rounded-xl text-left border transition text-xs flex flex-col justify-between border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700";
      });

      const reader = new FileReader();
      reader.onload = (evt) => {
        activeImageBase64 = evt.target.result;
        document.getElementById("img-view-original").src = activeImageBase64;
        processImage();
      };
      reader.readAsDataURL(file);
    }
  });

  // Klik piksel pada gambar asli untuk inspeksi matriks angka
  const imgElem = document.getElementById("img-view-original");
  imgElem.addEventListener("click", (e) => {
    const rect = imgElem.getBoundingClientRect();
    const xRatio = imgElem.naturalWidth / rect.width;
    const yRatio = imgElem.naturalHeight / rect.height;

    const clickX = Math.round((e.clientX - rect.left) * xRatio);
    const clickY = Math.round((e.clientY - rect.top) * yRatio);

    activeInspectPoint = [clickX, clickY];
    document.getElementById("label-active-inspect").textContent = `(X=${clickX}, Y=${clickY})`;
    processImage(activeInspectPoint);
  });
}

async function processImage(inspectPt = null) {
  const procBtn = document.getElementById("btn-process-image");
  procBtn.disabled = true;
  procBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> <span>Menghitung Turunan Numerik...</span>`;

  try {
    const method = document.getElementById("img-method-select").value;
    const threshold = parseFloat(document.getElementById("threshold-slider").value);

    const payload = {
      method: method,
      threshold: threshold,
      inspect_point: inspectPt
    };

    if (activeImageBase64) {
      payload.image = activeImageBase64;
    } else if (currentDatasetId) {
      payload.dataset_id = currentDatasetId;
    }

    const res = await fetch("/api/process_image", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const json = await res.json();
    if (json.status !== "success") throw new Error(json.message);

    const d = json.data;

    // Perbarui tampilan gambar visual
    document.getElementById("img-view-original").src = d.images.original;
    document.getElementById("img-view-edge").src = d.images.edge_map;
    document.getElementById("img-view-objects").src = d.images.annotated_objects;

    // Badges statistik
    document.getElementById("badge-dims").textContent = `${d.image_dims.width}x${d.image_dims.height}`;
    document.getElementById("badge-edge-pct").textContent = `${d.stats.edge_percentage}% tepi (${d.stats.edge_pixels} px)`;
    document.getElementById("badge-obj-count").textContent = `${d.stats.objects_count} Objek Terdeteksi`;

    // Render Tabel Angka Matriks 5x5
    render5x5Matrices(d.sample_matrices);

    // Render Hitungan Manual 1 Piksel
    renderManualTrace(d.manual_verification);

    // Render Tabel Data Numerik Objek
    renderObjectsTable(d.detected_objects);

  } catch (err) {
    alert("Gagal memproses gambar: " + err.message);
  } finally {
    procBtn.disabled = false;
    procBtn.innerHTML = `<i class="fa-solid fa-play"></i> <span>Jalankan Deteksi Objek</span>`;
  }
}

function render5x5Matrices(matrices) {
  const xRange = matrices.x_range;
  const yRange = matrices.y_range;
  const center = matrices.center_point;

  document.getElementById("matrix-coord-badge").textContent = `Pusat Sampel: X=${center.x}, Y=${center.y} (Area 5x5)`;

  const makeTableHTML = (data2D, isFloat = false) => {
    let html = '<table class="w-full text-center border-collapse border border-slate-300 bg-white">';
    // Header
    html += '<tr class="bg-slate-100 text-[10px] text-slate-500"><th class="border border-slate-300 p-0.5">Y\\X</th>';
    xRange.forEach(x => {
      const isCenterX = (x === center.x);
      html += `<th class="border border-slate-300 p-0.5 ${isCenterX ? 'bg-indigo-100 text-indigo-900 font-bold' : ''}">${x}</th>`;
    });
    html += '</tr>';

    // Body
    data2D.forEach((row, rIdx) => {
      const yVal = yRange[rIdx];
      const isCenterY = (yVal === center.y);
      html += `<tr><td class="border border-slate-300 p-0.5 bg-slate-100 text-[10px] ${isCenterY ? 'bg-indigo-100 text-indigo-900 font-bold' : ''}">${yVal}</td>`;
      row.forEach((val, cIdx) => {
        const isCenterCell = (xRange[cIdx] === center.x && yVal === center.y);
        const cellClass = isCenterCell 
          ? 'bg-amber-100 font-bold text-amber-900 border-2 border-amber-500' 
          : 'border border-slate-200';
        const displayVal = isFloat ? parseFloat(val).toFixed(1) : val;
        html += `<td class="${cellClass} p-1">${displayVal}</td>`;
      });
      html += '</tr>';
    });
    html += '</table>';
    return html;
  };

  document.getElementById("mat-f-table").innerHTML = makeTableHTML(matrices.f);
  document.getElementById("mat-fx-table").innerHTML = makeTableHTML(matrices.fx, true);
  document.getElementById("mat-fy-table").innerHTML = makeTableHTML(matrices.fy, true);
  document.getElementById("mat-G-table").innerHTML = makeTableHTML(matrices.G, true);
  document.getElementById("mat-bin-table").innerHTML = makeTableHTML(matrices.binary);
}

function renderManualTrace(trace) {
  const c = trace.center_point;
  const n = trace.neighbors;
  const container = document.getElementById("manual-trace-content");

  container.innerHTML = `
    <div class="grid grid-cols-1 md:grid-cols-2 gap-2 pb-1 border-b border-indigo-200/60">
      <div>
        <span class="text-indigo-950 font-bold">1. Nilai Intensitas Tetangga pada (X=${c.x}, Y=${c.y}):</span><br>
        • Piksel Pusat: f(x, y) = <b class="text-indigo-800">${n.f_center}</b><br>
        • Tetangga Kiri / Kanan: f(x-1, y) = ${n.f_left}, f(x+1, y) = ${n.f_right}<br>
        • Tetangga Atas / Bawah: f(x, y-1) = ${n.f_up}, f(x, y+1) = ${n.f_down}
      </div>
      <div>
        <span class="text-indigo-950 font-bold">2. Substitusi Rumus Beda Hingga:</span><br>
        • Turunan Horisontal: fx = ${trace.fx_calc}<br>
        • Turunan Vertikal: fy = ${trace.fy_calc}<br>
        • Kekuatan Tepi Total: G = ${trace.G_calc}
      </div>
    </div>
    <div class="pt-1 flex items-center justify-between text-xs">
      <span>Evaluasi Ambang Batas: <b>G ≥ ${trace.threshold}</b></span>
      <span class="px-2.5 py-0.5 rounded font-bold ${trace.decision.includes('TEPI') ? 'bg-emerald-600 text-white' : 'bg-slate-400 text-white'}">
        Keputusan: ${trace.decision}
      </span>
    </div>
  `;
}

function renderObjectsTable(objects) {
  const tbody = document.getElementById("objects-table-body");
  tbody.innerHTML = "";

  if (!objects || objects.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" class="p-3 text-center text-slate-400">Tidak ada objek yang terdeteksi dengan threshold saat ini. Coba turunkan nilai Threshold slider.</td></tr>`;
    return;
  }

  objects.forEach(obj => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50 transition";
    tr.innerHTML = `
      <td class="p-2.5 font-bold text-indigo-700">${obj.id}</td>
      <td class="p-2.5">${obj.x_min}</td>
      <td class="p-2.5">${obj.y_min}</td>
      <td class="p-2.5">${obj.width} px</td>
      <td class="p-2.5">${obj.height} px</td>
      <td class="p-2.5 font-bold text-slate-800">(${obj.cx}, ${obj.cy})</td>
      <td class="p-2.5">${obj.area.toLocaleString()} px</td>
      <td class="p-2.5 text-amber-700 font-bold">${obj.mean_gradient}</td>
    `;
    tbody.appendChild(tr);
  });
}
