(function () {
    const maxFileSizeBytes = 8 * 1024 * 1024;
    const body = document.body;
    const themeToggle = document.getElementById("themeToggle");
    const resumeInput = document.getElementById("resume");
    const uploadZone = document.getElementById("uploadZone");
    const fileName = document.getElementById("fileName");
    const fileMeta = document.getElementById("fileMeta");
    const jdTextarea = document.getElementById("job_description");
    const jdCounter = document.getElementById("jdCounter");
    const form = document.getElementById("analysisForm");
    const analyzeButton = document.getElementById("analyzeButton");
    const resetButton = document.getElementById("resetButton");

    function setTheme(theme) {
        body.setAttribute("data-theme", theme);
        localStorage.setItem("resumeAnalyzerTheme", theme);
        updateThemeIcon(theme);
        refreshCharts();
    }

    function updateThemeIcon(theme) {
        if (!themeToggle) {
            return;
        }
        themeToggle.innerHTML = theme === "dark" ? '<i data-lucide="moon"></i>' : '<i data-lucide="sun"></i>';
        if (window.lucide) {
            window.lucide.createIcons();
        }
    }

    function initTheme() {
        const savedTheme = localStorage.getItem("resumeAnalyzerTheme");
        const systemPrefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
        setTheme(savedTheme || (systemPrefersDark ? "dark" : "light"));
    }

    function formatBytes(bytes) {
        if (!bytes) {
            return "0 KB";
        }
        const units = ["B", "KB", "MB"];
        let size = bytes;
        let unitIndex = 0;
        while (size >= 1024 && unitIndex < units.length - 1) {
            size /= 1024;
            unitIndex += 1;
        }
        return `${size.toFixed(unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`;
    }

    function updateFileDisplay(file) {
        if (!fileName || !fileMeta) {
            return;
        }
        if (!file) {
            fileName.textContent = "Choose or drop a PDF resume";
            fileMeta.textContent = "PDF only, up to 8 MB";
            return;
        }
        fileName.textContent = file.name;
        fileMeta.textContent = `${formatBytes(file.size)} selected`;
    }

    function validateSelectedFile() {
        if (!resumeInput || !resumeInput.files.length) {
            return true;
        }
        const file = resumeInput.files[0];
        const isPdf = file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
        if (!isPdf) {
            alert("Please choose a PDF resume.");
            resumeInput.value = "";
            updateFileDisplay(null);
            return false;
        }
        if (file.size > maxFileSizeBytes) {
            alert("Resume PDF must be 8 MB or smaller.");
            resumeInput.value = "";
            updateFileDisplay(null);
            return false;
        }
        updateFileDisplay(file);
        return true;
    }

    function updateWordCounter() {
        if (!jdTextarea || !jdCounter) {
            return;
        }
        const words = jdTextarea.value.trim().split(/\s+/).filter(Boolean);
        jdCounter.textContent = `${words.length} ${words.length === 1 ? "word" : "words"}`;
    }

    function initUploadZone() {
        if (!uploadZone || !resumeInput) {
            return;
        }
        resumeInput.addEventListener("change", validateSelectedFile);
        ["dragenter", "dragover"].forEach((eventName) => {
            uploadZone.addEventListener(eventName, (event) => {
                event.preventDefault();
                uploadZone.classList.add("drag-active");
            });
        });
        ["dragleave", "drop"].forEach((eventName) => {
            uploadZone.addEventListener(eventName, (event) => {
                event.preventDefault();
                uploadZone.classList.remove("drag-active");
            });
        });
        uploadZone.addEventListener("drop", (event) => {
            const file = event.dataTransfer.files[0];
            if (!file) {
                return;
            }
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(file);
            resumeInput.files = dataTransfer.files;
            validateSelectedFile();
        });
    }

    function initFormState() {
        if (jdTextarea) {
            jdTextarea.addEventListener("input", updateWordCounter);
            updateWordCounter();
        }
        if (resetButton) {
            resetButton.addEventListener("click", () => {
                setTimeout(() => {
                    updateFileDisplay(null);
                    updateWordCounter();
                }, 0);
            });
        }
        if (form && analyzeButton) {
            form.addEventListener("submit", (event) => {
                if (!validateSelectedFile()) {
                    event.preventDefault();
                    return;
                }
                analyzeButton.disabled = true;
                analyzeButton.innerHTML = '<span class="spinner-border spinner-border-sm" aria-hidden="true"></span><span>Analyzing</span>';
            });
        }
    }

    function getCssVar(name) {
        return getComputedStyle(body).getPropertyValue(name).trim();
    }

    function plotChart(elementId, figure) {
        const target = document.getElementById(elementId);
        if (!target || !figure || !window.Plotly) {
            return;
        }
        const textColor = getCssVar("--text");
        const mutedColor = getCssVar("--muted");
        const gridColor = getCssVar("--border");
        figure.layout = figure.layout || {};
        figure.layout.font = Object.assign({}, figure.layout.font, { color: textColor });
        figure.layout.xaxis = Object.assign({}, figure.layout.xaxis, { color: mutedColor, gridcolor: gridColor });
        figure.layout.yaxis = Object.assign({}, figure.layout.yaxis, { color: mutedColor, gridcolor: gridColor });
        window.Plotly.newPlot(target, figure.data, figure.layout, {
            responsive: true,
            displayModeBar: false,
        });
    }

    function initCharts() {
        if (!window.resumeAnalyzerCharts || !window.Plotly) {
            return;
        }
        plotChart("atsGauge", window.resumeAnalyzerCharts.atsGauge);
        plotChart("keywordPie", window.resumeAnalyzerCharts.keywordPie);
        plotChart("skillsBar", window.resumeAnalyzerCharts.skillsBar);
    }

    function refreshCharts() {
        if (!window.Plotly || !window.resumeAnalyzerCharts) {
            return;
        }
        window.requestAnimationFrame(initCharts);
    }

    if (themeToggle) {
        themeToggle.addEventListener("click", () => {
            const nextTheme = body.getAttribute("data-theme") === "dark" ? "light" : "dark";
            setTheme(nextTheme);
        });
    }

    window.addEventListener("resize", () => {
        ["atsGauge", "keywordPie", "skillsBar"].forEach((id) => {
            const element = document.getElementById(id);
            if (element && window.Plotly) {
                window.Plotly.Plots.resize(element);
            }
        });
    });

    initTheme();
    initUploadZone();
    initFormState();
    initCharts();

    if (window.lucide) {
        window.lucide.createIcons();
    }
})();
