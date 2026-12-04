const API = "http://127.0.0.1:8000";


// CLOCK AND DATE

function updateClock() {
    const now = new Date();

    document.getElementById("clock").textContent =
        now.toLocaleTimeString("en-GB");

    document.getElementById("date").textContent =
        now.toLocaleDateString("en-GB", {
            weekday: "short",
            day: "2-digit",
            month: "short",
            year: "numeric"
        });
}

updateClock();
setInterval(updateClock, 1000);


// ANIMATED COUNTERS

function animateCounters() {
    document.querySelectorAll(".counter").forEach(counter => {
        const target = Number(counter.dataset.target);
        const duration = 1200;
        const start = performance.now();

        function update(currentTime) {
            const progress = Math.min((currentTime - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);

            counter.textContent = Math.floor(target * eased);

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    });
}

animateCounters();


// TRAFFIC CHART

let trafficChart;

function createTrafficChart(period = "week") {
    const labels = period === "week"
        ? ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        : Array.from({length: 30}, (_, i) => `Day ${i + 1}`);

    const values = period === "week"
        ? [820, 1100, 950, 1450, 1200, 1700, 1329]
        : Array.from({length: 30}, () => Math.floor(500 + Math.random() * 1300));

    if (trafficChart) trafficChart.destroy();

    trafficChart = new Chart(
        document.getElementById("trafficChart"),
        {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label: "Vehicle Activity",
                    data: values,
                    borderColor: "#a78bfa",
                    backgroundColor: "rgba(167,139,250,.12)",
                    fill: true,
                    tension: .4,
                    borderWidth: 2,
                    pointRadius: 3,
                    pointBackgroundColor: "#42d9e8",
                    pointBorderColor: "#13172b",
                    pointHoverRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: {
                            color: "#858ba6",
                            font: { size: 9 },
                            maxTicksLimit: 8
                        },
                        border: { display: false }
                    },
                    y: {
                        grid: { color: "rgba(255,255,255,.06)" },
                        ticks: {
                            color: "#858ba6",
                            font: { size: 9 }
                        },
                        border: { display: false }
                    }
                }
            }
        }
    );
}


// EVENT DONUT CHART

function createEventChart() {
    new Chart(document.getElementById("eventChart"), {
        type: "doughnut",
        data: {
            labels: ["Traffic", "Vehicles", "System", "Other"],
            datasets: [{
                data: [45, 30, 15, 10],
                backgroundColor: [
                    "#a78bfa",
                    "#42d9e8",
                    "#ffb86b",
                    "#6295ff"
                ],
                borderWidth: 0,
                hoverOffset: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "78%",
            plugins: {
                legend: { display: false }
            }
        }
    });
}

if (window.Chart) {
    createTrafficChart();
    createEventChart();
}

document.getElementById("chartPeriod").addEventListener("change", e => {
    createTrafficChart(e.target.value);
});


// EVENTS TABLE

function renderEvents(events) {
    const table = document.getElementById("eventsTable");

    table.innerHTML = events.map(event => {
        const severity = event.severity.toLowerCase();
        const status = event.status.toLowerCase().replaceAll(" ", "-");

        return `
            <tr>
                <td>${event.id}<br><small>${event.type}</small></td>
                <td>${event.area}</td>
                <td><span class="severity severity-${severity}">${event.severity}</span></td>
                <td><span class="event-status status-${status}">${event.status}</span></td>
            </tr>
        `;
    }).join("");
}


// API CONNECTION

async function loadDashboard() {
    try {
        const response = await fetch(`${API}/api/dashboard/stats`);
        if (!response.ok) throw new Error("API unavailable");

        const data = await response.json();

        const mapping = {
            cameras: data.cameras,
            online: data.online_cameras,
            vehicles: data.vehicles,
            events: data.events
        };

        document.querySelectorAll(".counter").forEach((element, index) => {
            const keys = ["cameras", "online", "vehicles", "events"];
            element.dataset.target = mapping[keys[index]];
        });

        animateCounters();

        document.getElementById("apiHealth").textContent = "Connected";
        document.getElementById("apiDot").classList.remove("pending-dot");

    } catch (error) {
        document.getElementById("apiHealth").textContent = "Unavailable";
        document.getElementById("apiDot").classList.add("pending-dot");
        console.error(error);
    }

    try {
        const response = await fetch(`${API}/api/events`);
        if (!response.ok) throw new Error("Events unavailable");

        const events = await response.json();
        renderEvents(events);

    } catch (error) {
        renderEvents([
            {
                id: "DEMO-001",
                type: "Traffic Density",
                area: "Demo Zone A",
                severity: "Medium",
                status: "Under Review"
            }
        ]);
    }
}

loadDashboard();

document.getElementById("refreshBtn").addEventListener("click", loadDashboard);
document.getElementById("refreshData").addEventListener("click", loadDashboard);


// MOBILE MENU

document.getElementById("mobileMenu").addEventListener("click", () => {
    document.getElementById("sidebar").classList.toggle("open");
});

document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => {
        document.querySelectorAll(".nav-link").forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");
        document.getElementById("sidebar").classList.remove("open");
    });
});


// INTERACTIVE DEMO MAP

function createMap() {
    if (!window.L) return;

    const map = L.map("cityMap", {
        zoomControl: false
    }).setView([33.5731, -7.5898], 12);

    L.control.zoom({ position: "bottomright" }).addTo(map);

    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
        attribution: '&copy; OpenStreetMap &copy; CARTO',
        subdomains: "abcd",
        maxZoom: 19
    }).addTo(map);

    const cameras = [
        [33.5731, -7.5898, "CAM-001"],
        [33.5890, -7.6030, "CAM-002"],
        [33.5600, -7.5700, "CAM-003"],
        [33.5800, -7.5500, "CAM-004"]
    ];

    cameras.forEach(camera => {
        L.circleMarker([camera[0], camera[1]], {
            radius: 7,
            color: "#42d9e8",
            fillColor: "#42d9e8",
            fillOpacity: 1,
            weight: 2
        }).addTo(map).bindPopup(`<b>${camera[2]}</b><br>Virtual Demo Camera`);
    });

    L.circleMarker([33.575, -7.600], {
        radius: 8,
        color: "#ffb86b",
        fillColor: "#ffb86b",
        fillOpacity: 1
    }).addTo(map).bindPopup("<b>EVT-001</b><br>Simulated Event");
}

createMap();


// MAP FIX WHEN LOADED

setTimeout(() => {
    window.dispatchEvent(new Event("resize"));
}, 500);
