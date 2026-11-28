
document.addEventListener("DOMContentLoaded", function () {

    // Search and filter transactions
    const search = document.getElementById("search");
    const table = document.getElementById("expenseTable");

    if (search && table) {
        search.addEventListener("input", function () {
            const value = search.value.toLowerCase();

            table.querySelectorAll("tr").forEach(function (row) {
                row.style.display = row.innerText.toLowerCase().includes(value)
                    ? ""
                    : "none";
            });
        });
    }

    // Load category chart
    fetch("/api/expenses")
        .then(response => response.json())
        .then(data => {

            const totals = {};

            data.forEach(expense => {
                totals[expense.category] =
                    (totals[expense.category] || 0) + expense.amount;
            });

            const canvas = document.getElementById("expenseChart");

            if (canvas && typeof Chart !== "undefined") {
                new Chart(canvas, {
                    type: "doughnut",
                    data: {
                        labels: Object.keys(totals),
                        datasets: [{
                            data: Object.values(totals),
                            backgroundColor: [
                                "#7360ec",
                                "#3397ec",
                                "#20a879",
                                "#ffb547",
                                "#ff6b81",
                                "#53c7c7",
                                "#a879d8",
                                "#9da7bb"
                            ],
                            borderWidth: 2,
                            borderColor: "#ffffff"
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: "bottom"
                            }
                        }
                    }
                });
            }
        })
        .catch(error => console.error("Chart error:", error));

});
