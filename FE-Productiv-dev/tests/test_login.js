// Test script for Supabase authentication
// Run with: node tests/test_login.js

// For Node.js, we need to use a different approach since ESM imports from URLs don't work
// We'll test the API keys by making direct HTTP requests to Supabase

async function testSupabaseAPI() {
  const supabaseUrl = 'https://trcozurolmtvxpkqiwhd.supabase.co';
  const supabaseKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRyY296dXJvbG10dnhwa3Fpd2hkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAzNjcxODgsImV4cCI6MjA3NTk0MzE4OH0.uL1HEsgh5i9gSj1apZCoLXXplI5Ub8Yxoj9zYEtzwsI';

  console.log('🔍 Testing Supabase API connectivity...');

  try {
    // Test signup endpoint (this should work if API key is valid)
    const testEmail = `fedinop265@inupup.com`;
    const testPassword = 'boy123';

    const response = await fetch(`${supabaseUrl}/auth/v1/signup`, {
      method: 'POST',
      headers: {
        'apikey': supabaseKey,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        email: testEmail,
        password: testPassword
      })
    });

    console.log(`📡 Supabase Signup Test Status: ${response.status} ${response.statusText}`);

    if (response.status === 200 || response.status === 201) {
      console.log('✅ Supabase API key appears to be valid for auth');
      return true;
    } else {
      const errorText = await response.text();
      console.log('❌ Supabase API key invalid for auth operations');
      console.log('Error details:', errorText);
      return false;
    }
  } catch (error) {
    console.error('❌ Failed to connect to Supabase:', error.message);
    return false;
  }
}

async function initSupabase() {
  // For Node.js testing, we'll just validate the API key
  const isValid = await testSupabaseAPI();
  if (isValid) {
    console.log('✅ Supabase API validation passed');
    return true;
  } else {
    console.log('❌ Supabase API validation failed');
    return false;
  }
}

async function testLogin(email, password) {
  console.log('ℹ️  Login test skipped (Supabase client not available in Node.js test)');
  return false;
}

async function testSignup(email, password) {
  console.log('ℹ️  Signup test skipped (Supabase client not available in Node.js test)');
  return false;
}

async function testSession() {
  console.log('ℹ️  Session check skipped (Supabase client not available in Node.js test)');
}

// Main test function
async function runTests() {
  console.log('🚀 Starting Supabase Auth Tests\n');

  // Initialize Supabase
  const initialized = await initSupabase();
  if (!initialized) return;

  // Test current session
  await testSession();

  // Test credentials (replace with your test credentials)
  const testEmail = 'test@example.com';
  const testPassword = 'testpassword123';

  console.log('\n--- Testing Login ---');
  const token = await testLogin(testEmail, testPassword);

  if (!token) {
    console.log('\n--- Testing Signup (if login failed) ---');
    await testSignup(testEmail, testPassword);
  }

  console.log('\n--- Final Session Check ---');
  await testSession();

  console.log('\n🏁 Tests completed');
}

// Run tests if this file is executed directly
if (typeof window === 'undefined') {
  // Node.js environment
  runTests();
} else {
  // Browser environment - expose functions globally
  window.testSupabaseLogin = runTests;
  window.testLogin = testLogin;
  window.testSignup = testSignup;
  window.testSession = testSession;
  console.log('🔧 Supabase test functions loaded. Run testSupabaseLogin() to start tests.');
}