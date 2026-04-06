/** @odoo-module **/

console.log("FILTER JS ACTIVE");

document.addEventListener("DOMContentLoaded", function () {

    const filterBar = document.querySelector(".modern-filter-bar");
    if (!filterBar) return;
    
    filterBar.addEventListener("click", function (e) {

        const item = e.target.closest(".dropdown-item.post_link");
        if (!item) return;

        const selectedText = item.innerText.trim();

        const dropdown = item.closest(".dropdown.nav-item.filter-item");
        if (!dropdown) return;

        const label = dropdown.querySelector(".filter-label");
        if (!label) return;

        label.innerText = selectedText;
    });

    
    filterBar.addEventListener("click", function (e) {

        const clearBtn = e.target.closest(".clear-filters-btn");
        if (!clearBtn) return;

        document.querySelectorAll(".filter-label").forEach(label => {
            const def = label.dataset.default;
            label.innerText = def;
        });

    });

});
