
let today = new Date();
let currentStartDate = new Date(today);
let displayedMonth = new Date(today);
const daysContainer = document.getElementById('days-container');
const currentMonthYear = document.getElementById('current-month-year');
const attendanceMessage = document.getElementById('attendance-message');
let selectedYear = null;
const userBranch = document.getElementById('user-branch').value;

document.addEventListener('DOMContentLoaded', function () {
    fetchSubjects();
    document.getElementById('subject').addEventListener('change', function () {
        fetchYearBySubject(this.value, userBranch);
    });
});

function fetchSubjects() {
    fetch('/get-subjectsss/')
        .then(response => response.json())
        .then(data => {
            const subjectSelect = document.getElementById('subject');
            subjectSelect.innerHTML = ''; // Clear existing options

            // Always add the placeholder option
            const placeholderOption = document.createElement('option');
            placeholderOption.value = "";
            placeholderOption.disabled = true;
            placeholderOption.selected = true;
            placeholderOption.textContent = "Select Subject";
            subjectSelect.appendChild(placeholderOption);

            if (data.subjects) {
                data.subjects.forEach(subject => {
                    const option = document.createElement('option');
                    option.value = subject.name;
                    option.textContent = subject.name;
                    subjectSelect.appendChild(option);
                });
            } else {
                subjectSelect.innerHTML = '<option value="">No subjects available</option>';
            }
        })
        .catch(error => console.error('Error fetching subjects:', error));
}

function fetchYearBySubject(subjectName, branch) {
    fetch(`/get-year/?subject=${subjectName}&branch=${branch}`)
        .then(response => response.json())
        .then(data => {
            selectedYear = data.year || null;
            if (!selectedYear) {
                console.log("No year found for the selected subject and branch.");
            }
        })
        .catch(error => console.error('Error fetching year:', error));
}

function checkAttendance(date) {
    const section = document.getElementById('section_id').value;
    const subject = document.getElementById('subject').value;
    const yearValue = selectedYear;
    const formattedDate = formatDate(date);

    fetch(`/faculty-check-attendance/?date=${formattedDate}&year=${yearValue}&section=${section}&subject=${subject}`)
        .then(response => response.json())
        .then(data => {
            attendanceMessage.innerHTML = ''; // Clear previous messages

            if (data.usernames_by_code && Object.keys(data.usernames_by_code).length > 0) {
                // Create a container for the codes and usernames
                const codesContainer = document.createElement('div');
                codesContainer.className = 'codes-container';

                // Initialize a counter for numbering
                let codeCounter = 1;

                // Get today's date for comparison
                const today = new Date();
                const todayFormatted = formatDate(today); // Ensure formatDate returns date in the same format as formattedDate

                // Iterate over each unique code
                for (const uniqueCode in data.usernames_by_code) {
                    const codeSection = document.createElement('div');
                    codeSection.className = 'code-section';

                    // Create heading with the code counter
                    const codeHeading = document.createElement('h3');
                    codeHeading.innerText = `Code ${codeCounter}`; // Display the unique code
                    codeSection.appendChild(codeHeading);

                    const usernamesContainer = document.createElement('div');
                    usernamesContainer.className = 'usernames-container'; // Container for usernames

                    const usernames = data.usernames_by_code[uniqueCode];
                    usernames.forEach(username => {
                        addUserToContainer(usernamesContainer, username, uniqueCode, formattedDate);
                    });

                    // Add "Add User" button for this code section only if today’s date matches the formatted date
                    if (todayFormatted === formattedDate) {
                        const addUserBtn = document.createElement('button');
                        addUserBtn.innerText = '➕ Add User';
                        addUserBtn.className = 'add-user-btn';
                        addUserBtn.onclick = function() {
                            const newUsername = prompt('Enter username:');
                            if (newUsername) {
                                addUserToContainer(usernamesContainer, newUsername, uniqueCode, formattedDate);
                            }
                        };
                        codeSection.appendChild(addUserBtn); // Append button to the code section
                    }

                    codeSection.appendChild(usernamesContainer); // Append usernames container to code section
                    codesContainer.appendChild(codeSection); // Append code section to the main container

                    // Increment the counter for the next code
                    codeCounter++;
                }

                attendanceMessage.appendChild(codesContainer); // Add the codes container to the message area
            } else {
                attendanceMessage.innerText = `No submissions for ${formattedDate}.`;
            }
        })
        .catch(error => {
            console.error('Error:', error);
            attendanceMessage.innerText = 'Error fetching submissions.';
        });
}


function addUserToContainer(container, username, uniqueCode, formattedDate) {
    const userDiv = document.createElement('div');
    userDiv.className = 'user-container';

    const usernameText = document.createElement('span');
    usernameText.className = 'username';
    usernameText.innerText = username;
    userDiv.appendChild(usernameText);

    const dots = document.createElement('span');
    dots.className = 'dots';
    dots.innerHTML = '&#8942;';
    userDiv.appendChild(dots);

    const dropdown = document.createElement('div');
    dropdown.className = 'dropdown';

    const removeBtn = document.createElement('div');
    removeBtn.className = 'remove-btn';
    removeBtn.innerText = 'Remove';

    removeBtn.onclick = function () {
        dropdown.style.display = 'none'; // Immediately hide dropdown
        removeUserSubmission(uniqueCode, username, formattedDate)
            .then(() => {
                userDiv.remove(); // Remove the user div from the DOM
            })
            .catch(err => {
                console.error('Error removing submission:', err);
                alert('Failed to remove submission. Please try again.');
            });
    };

    dropdown.appendChild(removeBtn);
    userDiv.appendChild(dropdown);

    dots.onclick = function () {
        dropdown.style.display = dropdown.style.display === 'none' ? 'block' : 'none';
    };

    // Save the user to the database
    saveUserSubmission(username, uniqueCode, formattedDate);
    container.appendChild(userDiv); // Append userDiv to usernamesContainer
}

function saveUserSubmission(username, uniqueCode) {
    const selectedSubject = document.getElementById('subject').value;  // Get the selected subject
    const branch = document.getElementById('branch').value;  // Get the branch
    const year = document.getElementById('year').value;  // Get the year
    const section = document.getElementById('section').value;  // Get the section

    const data = {
        username: username,
        unique_code: uniqueCode,
        subject: selectedSubject,
        branch: branch,  // Add branch to the data
        year: year,      // Add year to the data
        section: section, // Add section to the data
    };

    console.log(data);  // Debugging line to check the data being sent

    fetch('/save-submission/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'), // Get CSRF token if applicable
        },
        body: JSON.stringify(data),
    })
    .then(response => {
        if (!response.ok) {  // Check for response status
            return response.json().then(err => { throw new Error(err.message); });
        }
        return response.json();
    })
    .then(data => {
        if (data.status === 'success') {
            console.log('Submission saved successfully:', data);
        } else {
            console.error('Error saving submission:', data.message);
        }
    })
    .catch((error) => {
        console.error('Error saving submission:', error);
    });
}


// Assuming this is the function that handles the removal of the submission
function removeUserSubmission(uniqueCode, username, formattedDate) {
    return new Promise((resolve, reject) => {
        fetch('/remove-submission/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: `username=${encodeURIComponent(username)}&date_submitted=${encodeURIComponent(formattedDate)}&unique_code=${encodeURIComponent(uniqueCode)}`
        })
            .then(response => {
                if (response.ok) {
                    resolve(); // Resolve promise on successful removal
                } else {
                    reject('Failed to remove submission.'); // Reject promise if removal fails
                }
            })
            .catch(error => {
                console.error('Fetch error:', error);
                reject('Network error occurred.');
            });
    });
}





function formatDate(date) {
    const year = date.getFullYear();
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const day = date.getDate().toString().padStart(2, '0');
    return `${year}-${month}-${day}`;
}

function renderDays() {
    daysContainer.innerHTML = '';
    attendanceMessage.innerText = '';
    currentMonthYear.innerText = `${displayedMonth.toLocaleString('default', { month: 'long' })} ${displayedMonth.getFullYear()}`;

    for (let i = 0; i < 7; i++) {  // Display 7 days
        let dayElement = document.createElement('div');
        let currentDay = new Date(currentStartDate);
        currentDay.setDate(currentStartDate.getDate() + i);
        dayElement.className = 'day';
        dayElement.innerText = currentDay.getDate();
        dayElement.onclick = function () { checkAttendance(currentDay); };
        daysContainer.appendChild(dayElement);
    }
}

function prevDays() {
    currentStartDate.setDate(currentStartDate.getDate() - 7);
    renderDays();
}

function nextDays() {
    currentStartDate.setDate(currentStartDate.getDate() + 7);
    renderDays();
}

function prevMonth() {
    displayedMonth.setMonth(displayedMonth.getMonth() - 1);
    currentStartDate.setMonth(displayedMonth.getMonth());
    renderDays();
}

function nextMonth() {
    displayedMonth.setMonth(displayedMonth.getMonth() + 1);
    currentStartDate.setMonth(displayedMonth.getMonth());
    renderDays();
}
function refreshAttendance() {
    // Re-render the days
    renderDays();

    // Fetch the attendance for the current displayed start date
    checkAttendance(currentStartDate);
}
renderDays();
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


function fetchYears() {
    const branch = document.getElementById('branch').value;
    const yearContainer = document.getElementById('year-container');
    yearContainer.classList.toggle('hidden', branch === '');
    document.getElementById('section-container').classList.add('hidden');
    document.getElementById('user-selection').classList.add('hidden');
    document.getElementById('back-button').classList.add('hidden');
}

function fetchSections() {
    const yearContainer = document.getElementById('section-container');
    yearContainer.classList.remove('hidden');
    document.getElementById('user-selection').classList.add('hidden');
    document.getElementById('back-button').classList.add('hidden');
}

function fetchUsers() {
    const branch = document.getElementById('branch').value;
    const year = document.getElementById('year').value;
    const section = document.getElementById('section').value;
    const userButtonsDiv = document.getElementById('user-buttons');
    userButtonsDiv.innerHTML = ""; // Clear previous buttons

    if (branch && year && section) {
        fetch(`/get-users?branch=${branch}&year=${year}&section=${section}`)
            .then(response => response.json())
            .then(data => {
                data.forEach(user => {
                    const button = document.createElement('button');
                    button.textContent = user.username;
                    button.className = 'button';
                    button.onclick = () => openOverallAttendance(user.username); // Call with username
                    userButtonsDiv.appendChild(button);
                });
                document.getElementById('user-selection').classList.remove('hidden');
                document.getElementById('back-button').classList.remove('hidden');
            })
            .catch(error => console.error('Error fetching users:', error));
    } else {
        document.getElementById('user-selection').classList.add('hidden');
        document.getElementById('back-button').classList.add('hidden');
    }
}





function openOverallAttendance(username) {
    // Redirect to the new overall attendance page with the selected username
    window.location.href = `/overall-attendance/${username}/`;  // Adjust based on your URL structure
}



function goBack() {
    document.getElementById('branch').selectedIndex = 0;
    document.getElementById('year').selectedIndex = 0;
    document.getElementById('section').selectedIndex = 0;
    document.getElementById('user-buttons').innerHTML = "";
    document.getElementById('user-selection').classList.add('hidden');
    document.getElementById('back-button').classList.add('hidden');
}



