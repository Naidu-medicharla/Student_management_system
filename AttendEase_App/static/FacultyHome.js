
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('time-input').style.display = 'none'; // Hide time input on page load
});

function showLabs() {
    document.getElementById('labs').style.display = 'block';
    document.getElementById('subjects').style.display = 'none'; // Hide subjects section
}
function showSubjects() {
    // Show the year input field
    document.getElementById('year-input').style.display = 'block';
    document.getElementById('subjects').innerHTML = ''; // Clear previous subjects
}
async function getSubjectsByYear() {
    const year = document.getElementById('year').value; // Get the selected year

    if (!year) {
        alert("Please select a year.");
        return;
    }

    const response = await fetch(`/get_subjects/${year}/`);  // Pass year as a URL parameter
    const data = await response.json();
    const subjectsDiv = document.getElementById('subjects');
    subjectsDiv.innerHTML = ''; // Clear previous content

    if (data.subjects && data.subjects.length > 0) {
        subjectsDiv.innerHTML = `<p>Your Subjects for Year ${year}</p>`;
        
        // To store unique subjects
        const uniqueSubjects = new Set();

        data.subjects.forEach(subject => {
            // Check if the subject name already exists in the set
            if (!uniqueSubjects.has(subject.name)) {
                uniqueSubjects.add(subject.name); // Add to the set

                subjectsDiv.innerHTML += `
                <div class="code-section">
                    <div>
                        <span>${subject.name}</span>
                        ${subject.sections.map(section => `
                        <button onclick="selectSection('${subject.name}', '${subject.year}', '${section}')">${section}</button>
                        `).join('')}
                    </div>
                </div>
                `;
            }
        });
    } else {
        subjectsDiv.innerHTML = `<p>No subjects available for Year ${year}.</p>`;
    }
}



let selectedSubject = null;
let selectedYear = null;
let selectedSection = null;

function selectSection(subject, year, section) {
    selectedSubject = subject;
    selectedYear = year;
    selectedSection = section;

    // Show time input and generate code button
    document.getElementById('time-input').style.display = 'block';
    document.getElementById('code-display').innerHTML = ''; // Clear any previous code display
}

function generateCode() {
    const timeRange = document.getElementById('time').value; // e.g., "9 a.m. - 9:50 a.m."
    const codeDisplay = document.getElementById('code-display');

    if (timeRange && selectedSubject && selectedYear && selectedSection) {
        const code = Math.floor(1000 + Math.random() * 9000); // Generate a 4-digit code
        codeDisplay.innerHTML = `Generated code: <strong>${code}</strong>`;

        // Split the time range into start and end times
        const [startTime, endTime] = timeRange.split(' - ').map(time => time.trim());
        const expirationTime = new Date(new Date().getTime() + 60 * 1000).toISOString();

        // Send the code and related information to the server
        fetch('/generate_code/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'), // Handle CSRF token
            },
            body: JSON.stringify({
                branch: "ECE", // Placeholder branch, replace with actual data if needed
                year: selectedYear,
                section: selectedSection,
                subject: selectedSubject,
                code: code,
                start_time: startTime, // Send start time
                end_time: endTime,     // Send end time
                expiration_time: expirationTime
            }),
        }).then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    alert('Code generated and saved successfully!');
                } else {
                    alert('Failed to save: ' + data.message);
                }
            }).catch(error => {
                alert('An error occurred: ' + error.message);
            });
    } else {
        alert('Please select a time and a section.');
    }
}


function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function viewAttendance() {
    window.location.href = '/faculty/view/';
}


function addPhoto() {
     document.getElementById('fileInput').click(); // Trigger file input click
 }

// Handle file upload
function handleFileUpload(event) {
    const file = event.target.files[0]; // Get the selected file
    if (file) {
        const formData = new FormData();
        formData.append('profile_photo', file);

        fetch('/upload_photo/', {  // Adjust the URL based on your URL configuration
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken'), // Get CSRF token
            },
        })
            .then(response => {
                if (response.ok) {
                    alert('Photo uploaded successfully!');
                    location.reload(); // Reload to see the updated profile picture
                } else {
                    alert('Failed to upload photo.');
                }
            })
            .catch(error => {
                console.error('Error uploading photo:', error);
            });
    }
}

window.onload = function () {
    // Get the URL to which the link points
    const targetUrl = document.getElementById('timetable-link').href;

    // Check if the current location is not the target URL
    if (window.location.href !== targetUrl) {
        // Simulate a click on the link
        document.getElementById('timetable-link').click();
    }
};