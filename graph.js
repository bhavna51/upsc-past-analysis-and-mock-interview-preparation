document.addEventListener("DOMContentLoaded", function () {
    async function loadData() {
        const response = await fetch("UPSC_CSE_Results.csv");
        const text = await response.text();
        const data = d3.csvParse(text);
        processAndVisualizeData(data);
    }

    function processAndVisualizeData(data) {
        data.forEach(d => {
            d.Year = +d.Year;
            d.Prelims_Score = +d.Prelims_Score;
            d.Mains_Score = +d.Mains_Score;
            d.Final_Score = +d.Final_Score;
            d["AIR (All India Rank)"] = +d["AIR (All India Rank)"];
        });

        // 1. Selection Breakdown Pie Chart
        let selectedCount = data.filter(d => d.Selection_Status === "Yes").length;
        let notSelectedCount = data.length - selectedCount;
        Plotly.newPlot("selection-pie", [{
            values: [selectedCount, notSelectedCount],
            labels: ["Selected", "Not Selected"],
            type: "pie"
        }], { title: "Selection Breakdown" });

        // 2. Performance Trends Over Years
        let yearlyScores = d3.rollups(data, v => d3.mean(v, d => d.Final_Score), d => d.Year);
        Plotly.newPlot("performance-trends", [{
            x: yearlyScores.map(d => d[0]),
            y: yearlyScores.map(d => d[1]),
            mode: "lines+markers",
            name: "Final Score"
        }], { title: "Performance Trends Over Years" });

        // 3. Final Score Distribution by Category
        Plotly.newPlot("score-distribution", [{
            x: data.map(d => d.Category),
            y: data.map(d => d.Final_Score),
            type: "violin"
        }], { title: "Final Score Distribution by Category" });

        // 4. Success Rate by Category
        let categorySuccess = d3.rollups(data, v => v.length, d => d.Category, d => d.Selection_Status);
        Plotly.newPlot("success-rate", [{
            x: categorySuccess.map(d => d[0]),
            y: categorySuccess.map(d => d[1]["Yes"] || 0),
            type: "bar"
        }], { title: "Success Rate by Category" });

        // 5. Service Allotment Trends
        let serviceCounts = d3.rollups(data, v => v.length, d => d.Service_Allotted);
        Plotly.newPlot("service-allotment", [{
            x: serviceCounts.map(d => d[0]),
            y: serviceCounts.map(d => d[1]),
            type: "bar"
        }], { title: "Service Allotment Trends" });

        // 6. Rank vs Score Correlation
        Plotly.newPlot("rank-score", [{
            x: data.map(d => d.Final_Score),
            y: data.map(d => d["AIR (All India Rank)"] ),
            mode: "markers",
            type: "scatter"
        }], { title: "Final Score vs. AIR Rank" });
    }

    loadData();
});
