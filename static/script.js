// Handles drag-and-drop / click-to-browse preview and the brief
// "scanning" animation shown while the form submits.

(function () {
  const dropzone = document.getElementById("dropzone");
  if (!dropzone) return; // result page has no upload form

  const fileInput = document.getElementById("file-input");
  const prompt = document.getElementById("dropzone-prompt");
  const previewImage = document.getElementById("preview-image");
  const submitBtn = document.getElementById("submit-btn");
  const scanOverlay = document.getElementById("scan-overlay");
  const form = document.getElementById("upload-form");

  function showPreview(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      previewImage.src = e.target.result;
      previewImage.classList.remove("hidden");
      prompt.classList.add("hidden");
      submitBtn.classList.remove("hidden");
    };
    reader.readAsDataURL(file);
  }

  // Click anywhere on the viewfinder opens the file picker
  dropzone.addEventListener("click", () => fileInput.click());

  fileInput.addEventListener("change", () => {
    if (fileInput.files && fileInput.files[0]) {
      showPreview(fileInput.files[0]);
    }
  });

  // Drag and drop support
  ["dragenter", "dragover"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
    });
  });

  dropzone.addEventListener("drop", (e) => {
    const file = e.dataTransfer.files && e.dataTransfer.files[0];
    if (file) {
      fileInput.files = e.dataTransfer.files;
      showPreview(file);
    }
  });

  // Brief scan animation while the page navigates to the result
  if (form) {
    form.addEventListener("submit", () => {
      scanOverlay.classList.add("active");
      submitBtn.disabled = true;
      submitBtn.textContent = "Analyzing…";
    });
  }
})();