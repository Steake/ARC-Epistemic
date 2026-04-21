// Epistemic ARC v2 Interface Engine
document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const loader = document.getElementById('loading');
    const errorMsg = document.getElementById('error-msg');
    
    // ApexCharts instances
    let overallChart, sourceChart, familyChart;

    // Theming for charts
    const chartTheming = {
        theme: { mode: 'dark' },
        chart: {
            background: 'transparent',
            toolbar: { show: false },
            fontFamily: 'Inter, sans-serif',
            animations: { enabled: true, easing: 'easeinout', speed: 800 }
        },
        grid: { borderColor: 'rgba(255,255,255,0.05)' },
        colors: ['#ff6b6b', '#2ed573'], // M0, M3
        dataLabels: {
            enabled: true,
            formatter: (val) => val.toFixed(1) + "%",
            style: { fontWeight: 600 }
        },
        tooltip: { theme: 'dark' }
    };

    // --- Drag & Drop Logic ---
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(e => 
        dropZone.addEventListener(e, preventDefaults, false));
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(e => 
        dropZone.addEventListener(e, () => dropZone.classList.add('dragover'), false));
    
    ['dragleave', 'drop'].forEach(e => 
        dropZone.addEventListener(e, () => dropZone.classList.remove('dragover'), false));

    dropZone.addEventListener('drop', (e) => handleFile(e.dataTransfer.files[0]));
    dropZone.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', (e) => handleFile(e.target.files[0]));

    function handleFile(file) {
        if (!file) return;
        errorMsg.classList.add('hidden');
        
        let ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'csv' && ext !== 'json') {
            showError("Invalid file type. Please upload a CSV or JSON file.");
            return;
        }

        const reader = new FileReader();
        loader.classList.remove('hidden');

        reader.onload = (e) => {
            const raw = e.target.result;
            try {
                if (ext === 'csv') {
                    Papa.parse(raw, {
                        header: true,
                        skipEmptyLines: true,
                        complete: function(results) { processData(results.data); },
                        error: function(err) { throw new Error(err.message); }
                    });
                } else {
                    const data = JSON.parse(raw);
                    processData(data);
                }
            } catch (err) {
                showError("Error parsing data: " + err.message);
                loader.classList.add('hidden');
            }
        };

        reader.readAsText(file);
    }

    function showError(msg) {
        errorMsg.textContent = msg;
        errorMsg.classList.remove('hidden');
    }

    function parseBool(val) {
        if (typeof val === 'boolean') return val;
        if (typeof val === 'string') return val.toLowerCase() === 'true' || val === '1';
        return !!val;
    }

    function getEpistemicFamily(tid) {
        if (!tid) return 'unknown';
        if (tid.startsWith('auto_')) {
            let parts = tid.split('_');
            for (let i = 0; i < parts.length; i++) {
                if (parts[i].length === 8 && /^[0-9a-f]+$/.test(parts[i])) {
                    return parts.slice(1, i).join('_');
                }
            }
            return parts.slice(1, -1).join('_');
        } else if (tid.startsWith('arc_agi_')) {
            return 'arc_agi_human';
        }
        return 'unknown';
    }

    // --- Data Processing & Computation ---
    function processData(data) {
        // Clean dataset formatting inconsistencies
        data.forEach(row => {
            row.M0 = parseBool(row.correct_m0);
            row.M3 = parseBool(row.correct_m3);
            row.family = getEpistemicFamily(row.task_id);
            row.source = row.source || (row.family === 'arc_agi_human' ? 'Human-Kaggle' : 'Synthetic');
        });

        // Compute top-level metrics
        let total = data.length;
        let m0_correct = data.filter(d => d.M0).length;
        let m3_correct = data.filter(d => d.M3).length;
        let recoveries = data.filter(d => !d.M0 && d.M3).length;
        let falsifications = data.filter(d => d.M0 && !d.M3).length;

        let m0_pct = (m0_correct / total) * 100;
        let m3_pct = (m3_correct / total) * 100;
        let lift = m3_pct - m0_pct;
        let rel_lift = (lift / m0_pct) * 100;

        // Update UI DOM
        document.getElementById('stat-total').textContent = total;
        document.getElementById('stat-sources').textContent = `Human: ${data.filter(d=>d.source==="Human-Kaggle").length} | Synth: ${data.filter(d=>d.source!=="Human-Kaggle").length}`;
        document.getElementById('stat-lift').textContent = `+${rel_lift.toFixed(1)}%`;
        document.getElementById('stat-recoveries').textContent = recoveries;
        document.getElementById('stat-falsifications').textContent = falsifications;

        // Compute specific groupings
        const srcScores = computeScores(data, 'source');
        
        // Exclude human tasks for family analysis to clearly show synthetic topologies
        const synthData = data.filter(d => d.source !== 'Human-Kaggle' && d.family !== 'arc_agi_human');
        const famScores = computeScores(synthData, 'family');

        setTimeout(() => {
            renderCharts(m0_pct, m3_pct, srcScores, famScores);
            document.getElementById('dashboard').classList.replace('dashboard-hidden', 'dashboard-visible');
            loader.classList.add('hidden');
        }, 500); // Visual breathing room for animations
    }

    function computeScores(data, groupByField) {
        let groups = {};
        data.forEach(d => {
            let key = d[groupByField] || 'Unknown';
            if (!groups[key]) groups[key] = { m0: 0, m3: 0, count: 0 };
            groups[key].count++;
            if (d.M0) groups[key].m0++;
            if (d.M3) groups[key].m3++;
        });

        return Object.keys(groups).map(k => ({
            name: k,
            N: groups[k].count,
            m0_pct: (groups[k].m0 / groups[k].count) * 100,
            m3_pct: (groups[k].m3 / groups[k].count) * 100
        })).sort((a,b) => b.m3_pct - a.m3_pct);
    }

    // --- Chart Rendering ---
    function renderCharts(m0Overall, m3Overall, srcScores, famScores) {
        // Destroy old ones if rendering new dataset
        if(overallChart) overallChart.destroy();
        if(sourceChart) sourceChart.destroy();
        if(familyChart) familyChart.destroy();

        // 1. Overall Chart
        var optOverall = {
            ...chartTheming,
            series: [{ name: 'Greedy Baseline', data: [m0Overall] }, { name: 'M3 Consensus', data: [m3Overall] }],
            chart: { ...chartTheming.chart, type: 'bar', height: 320 },
            plotOptions: { bar: { columnWidth: '40%', borderRadius: 6, dataLabels: { position: 'top' } } },
            dataLabels: { ...chartTheming.dataLabels, offsetY: -20 },
            xaxis: { categories: ['Overall Accuracy'], labels: { style: { colors: '#fff' } }, axisBorder: { show: false } },
            yaxis: { max: Math.max(m3Overall * 1.5, 10), labels: { style: { colors: 'var(--text-secondary)' } } },
            legend: { labels: { colors: '#fff' } }
        };
        overallChart = new ApexCharts(document.querySelector("#overall-chart"), optOverall);
        overallChart.render();

        // 2. Source Chart
        var optSource = {
            ...chartTheming,
            series: [
                { name: 'Greedy Baseline', data: srcScores.map(s => s.m0_pct) },
                { name: 'M3 Consensus', data: srcScores.map(s => s.m3_pct) }
            ],
            chart: { ...chartTheming.chart, type: 'bar', height: 320 },
            plotOptions: { bar: { columnWidth: '50%', borderRadius: 4, dataLabels: { position: 'top' } } },
            dataLabels: { ...chartTheming.dataLabels, offsetY: -20 },
            xaxis: { 
                categories: srcScores.map(s => `${s.name} (N=${s.N})`),
                labels: { style: { colors: '#fff' } },
                axisBorder: { show: false }
            },
            yaxis: { labels: { style: { colors: 'var(--text-secondary)' } } },
            legend: { labels: { colors: '#fff' } }
        };
        sourceChart = new ApexCharts(document.querySelector("#source-chart"), optSource);
        sourceChart.render();

        // 3. Family Chart (Synthetic)
        var optFamily = {
            ...chartTheming,
            series: [
                { name: 'Greedy Baseline', data: famScores.map(s => s.m0_pct) },
                { name: 'M3 Consensus', data: famScores.map(s => s.m3_pct) }
            ],
            chart: { ...chartTheming.chart, type: 'bar', height: 400 },
            plotOptions: { bar: { columnWidth: '60%', borderRadius: 4, dataLabels: { position: 'top' } } },
            dataLabels: { ...chartTheming.dataLabels, offsetY: -20 },
            xaxis: { 
                categories: famScores.map(s => [s.name, `N=${s.N}`]), // Multiline logic in ApexCharts natively uses arrays
                labels: { style: { colors: 'var(--text-secondary)', fontSize: '11px' } },
                axisBorder: { show: false }
            },
            yaxis: { title: { text: "Accuracy (%)", style: { color: 'var(--text-secondary)' } }, labels: { style: { colors: 'var(--text-secondary)' } } },
            tooltip: { y: { formatter: (val) => val.toFixed(1) + "%" } }
        };
        familyChart = new ApexCharts(document.querySelector("#family-chart"), optFamily);
        familyChart.render();
    }
});
