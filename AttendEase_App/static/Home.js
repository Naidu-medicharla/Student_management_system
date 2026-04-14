const container = document.getElementById('container');
const FacultyBtn = document.getElementById('facu-login');
const StudentBtn = document.getElementById('stud-login');

FacultyBtn.addEventListener('click', () =>{
    container.classList.add("active");
});

StudentBtn.addEventListener('click', () =>{
    container.classList.remove("active");
});



document.addEventListener("DOMContentLoaded", function() {
    document.body.classList.add('zoom-in');
});

document.addEventListener("click", function(e) {
    const target = e.target.closest("a");
    if (target && target.getAttribute("href") !== "#") {
        e.preventDefault();
        document.body.classList.add('zoom-out');
        setTimeout(() => {
            window.location.href = target.getAttribute("href");
        }, 500);
    }
});