// const fetch = require('node-fetch'); // If using Node.js < 18, install node-fetch

async function testAddTaskAPI() {
  // Direct test to FastAPI backend
  const url = 'http://host.docker.internal:8000/api/add-task';

  const testData = {
    task_name: "Test Task from Node.js",
    due_date: "2023-12-31",
    reasoning: "Testing the FastAPI backend add-task endpoint",
    category: "Testing"
  };

  try {
    console.log('Sending POST request to:', url);
    console.log('Request body:', JSON.stringify(testData, null, 2));

    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(testData)
    });

    const responseData = await response.json();

    console.log('Response status:', response.status);
    console.log('Response data:', JSON.stringify(responseData, null, 2));

    if (response.ok) {
      console.log('✅ Test passed: Task added successfully');
    } else {
      console.log('❌ Test failed: API returned error');
    }

  } catch (error) {
    console.error('❌ Test failed: Network error or server not running');
    console.error('Error details:', error.message);
  }
}

// Run the test
testAddTaskAPI();