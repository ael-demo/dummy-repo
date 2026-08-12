function applySort(sortBy) {
    const url = new URL(window.location.href);
    url.searchParams.set('sort_by', sortBy);
    url.searchParams.set('page', '1');
    window.location.href = url.toString();
}

function clearFilters() {
    const url = new URL(window.location.href);
    const searchParams = new URLSearchParams();

    const sortBy = url.searchParams.get('sort_by');
    if (sortBy) {
        searchParams.set('sort_by', sortBy);
    }

    window.location.href = window.location.pathname + (searchParams.toString() ? '?' + searchParams.toString() : '');
}

document.addEventListener('DOMContentLoaded', function() {
    const filterCheckboxes = document.querySelectorAll('.filter-checkbox input[type="checkbox"]');

    filterCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            applyFilters();
        });
    });
});

function applyFilters() {
    const url = new URL(window.location.href);
    const searchParams = new URLSearchParams();

    const categoryCheckboxes = document.querySelectorAll('input[name="category"]:checked');
    if (categoryCheckboxes.length > 0) {
        searchParams.set('category', categoryCheckboxes[0].value);
    }

    const brandCheckboxes = document.querySelectorAll('input[name="brand"]:checked');
    if (brandCheckboxes.length > 0) {
        searchParams.set('brand', brandCheckboxes[0].value);
    }

    const priceCheckboxes = document.querySelectorAll('input[name="price_max"]:checked');
    if (priceCheckboxes.length > 0) {
        searchParams.set('price_max', priceCheckboxes[0].value);
    }

    const ratingCheckboxes = document.querySelectorAll('input[name="rating_min"]:checked');
    if (ratingCheckboxes.length > 0) {
        searchParams.set('rating_min', ratingCheckboxes[0].value);
    }

    const sortBy = url.searchParams.get('sort_by');
    if (sortBy) {
        searchParams.set('sort_by', sortBy);
    }

    searchParams.set('page', '1');

    window.location.href = window.location.pathname + '?' + searchParams.toString();
}
