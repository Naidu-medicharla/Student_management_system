
// Function to show subjects for a selected day
function showSubjects(day) {
    // Hide all subjects
    const subjectElements = document.querySelectorAll('.subjects');
    subjectElements.forEach(element => {
        element.style.display = 'none';
    });

    // Show the selected day's subjects
    const selectedDayElement = document.getElementById(day);
    if (selectedDayElement) {
        selectedDayElement.style.display = 'block';
    }
}
