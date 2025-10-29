const express = require("express");
const dotenv = require("dotenv");
const { createClient } = require("@supabase/supabase-js");
const bodyParser = require("body-parser");
const cookieParser = require("cookie-parser");
const path = require("path");
const fs = require("fs");
// AI functionality removed - now handled by FastAPI backend
// const { generateTaskWithGemini, testGeminiConnection } = require("./src/Algorithm/algo");

// Task ID generation function (same as client-side)
function generateTaskId() {
  const timestamp = Date.now().toString(36).substring(-4); // Last 4 chars of timestamp
  const randomStr = Math.random().toString(36).substring(2, 4); // 2 random chars
  return `T${timestamp}${randomStr}`.toUpperCase();
}

dotenv.config();
const app = express();
const PORT = 3000;

// You'll need to create a .env file with your Supabase credentials
// Debug: Log environment variables
console.log('🔧 SERVER STARTUP: SUPABASE_URL =', process.env.SUPABASE_URL);
console.log('🔧 SERVER STARTUP: SUPABASE_KEY exists =', !!process.env.SUPABASE_KEY);
console.log('🔧 SERVER STARTUP: SUPABASE_KEY length =', process.env.SUPABASE_KEY?.length);
console.log('🔧 SERVER STARTUP: SUPABASE_KEY preview =', process.env.SUPABASE_KEY?.substring(0, 50) + '...');

const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_KEY);

// Test Supabase connection on startup
supabase.auth.getSession().then(({ data, error }) => {
  if (error) {
    console.error('🔧 SERVER STARTUP: Supabase connection test FAILED:', error.message);
  } else {
    console.log('🔧 SERVER STARTUP: Supabase connection test PASSED');
  }
}).catch(err => {
  console.error('🔧 SERVER STARTUP: Supabase connection test ERROR:', err.message);
});

app.use(bodyParser.urlencoded({ extended: true }));
app.use(bodyParser.json()); // Add JSON parsing middleware
app.use(cookieParser());

// CORS middleware to handle browser requests
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', 'http://localhost:3000');
  res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept, Authorization');
  res.header('Access-Control-Allow-Credentials', 'true');

  // Handle preflight requests
  if (req.method === 'OPTIONS') {
    res.sendStatus(200);
  } else {
    next();
  }
});

// Root route - always serve login page (no authentication bypass)
app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "login.html"));
});

app.post("/signup", async (req, res) => {
  const { email, password } = req.body;

  try {
    console.log('📝 SIGNUP: Starting signup process for:', email);

    // Create Supabase auth user
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: {
          email: email // Store email in user metadata
        }
      }
    });

    if (error) {
      console.error('❌ SIGNUP ERROR:', error.message);
      return res.redirect(`/error.html?msg=${encodeURIComponent(error.message)}`);
    }

    if (!data.user) {
      console.error('❌ SIGNUP ERROR: No user data returned');
      return res.redirect(`/error.html?msg=${encodeURIComponent('Signup failed - no user data')}`);
    }

    console.log('✅ SIGNUP SUCCESS: Supabase user created with ID:', data.user.id);

    // Create profile in FastAPI backend
    try {
      console.log('📝 SIGNUP: Creating profile in FastAPI backend...');
      const profileResponse = await fetch('http://localhost:8000/api/create-profile', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          supabase_user_id: data.user.id,
          email: email
        })
      });

      if (!profileResponse.ok) {
        const errorText = await profileResponse.text();
        console.error('❌ SIGNUP ERROR: Failed to create profile:', errorText);
        // Don't fail signup if profile creation fails - user can still log in
      } else {
        console.log('✅ SIGNUP SUCCESS: Profile created in FastAPI backend');
      }

    } catch (profileError) {
      console.error('❌ SIGNUP ERROR: Network error creating profile:', profileError.message);
      // Continue with signup even if profile creation fails
    }

    console.log('🎉 SIGNUP COMPLETE: Redirecting to success page');
    res.redirect("/signup_success.html");

  } catch (unexpectedError) {
    console.error('💥 SIGNUP UNEXPECTED ERROR:', unexpectedError);
    return res.redirect(`/error.html?msg=${encodeURIComponent('Unexpected signup error: ' + unexpectedError.message)}`);
  }
});


app.post("/login", async (req, res) => {
  const { email, password } = req.body;

  console.log('🔐 LOGIN ATTEMPT: Starting login process for:', email);
  console.log('🔐 LOGIN ATTEMPT: Password provided:', !!password);

  try {
    console.log('🔐 LOGIN ATTEMPT: Calling supabase.auth.signInWithPassword...');
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });

    if (error) {
      console.error('❌ LOGIN ERROR:', error.message);
      console.error('❌ LOGIN ERROR CODE:', error.status);
      console.error('❌ LOGIN ERROR DETAILS:', JSON.stringify(error, null, 2));
      return res.redirect(`/error.html?msg=${encodeURIComponent(error.message)}`);
    }

    if (!data || !data.session) {
      console.error('❌ LOGIN ERROR: No session data returned');
      return res.redirect(`/error.html?msg=${encodeURIComponent('No session data returned')}`);
    }

    console.log('✅ LOGIN SUCCESS: User authenticated');
    console.log('✅ LOGIN SUCCESS: User ID:', data.user?.id);
    console.log('✅ LOGIN SUCCESS: Email:', data.user?.email);
    console.log('✅ LOGIN SUCCESS: Session expires:', data.session.expires_at ? new Date(data.session.expires_at * 1000) : 'unknown');

    res.cookie("access_token", data.session.access_token, { httpOnly: false, secure: false, sameSite: 'lax' });

    // Also store in a client-accessible cookie for frontend API calls
    res.cookie("supabase_token", data.session.access_token, { httpOnly: false, secure: false, sameSite: 'lax' });
    res.redirect("/private");
  } catch (unexpectedError) {
    console.error('💥 LOGIN UNEXPECTED ERROR:', unexpectedError);
    console.error('💥 LOGIN UNEXPECTED ERROR STACK:', unexpectedError.stack);
    return res.redirect(`/error.html?msg=${encodeURIComponent('Unexpected login error: ' + unexpectedError.message)}`);
  }
});


app.get("/private", async (req, res) => {
  const token = req.cookies.access_token;
  if (!token) return res.redirect("/");

  const { data, error } = await supabase.auth.getUser(token);
  if (error) return res.redirect("/");

  // Ensure profile exists in FastAPI database
  try {
    console.log('🔍 LOGIN: Creating profile for user:', data.user.id, 'email:', data.user.email);
    const profileCheckResponse = await fetch('http://host.docker.internal:8000/api/create-profile', {
      // const profileCheckResponse = await fetch('http://localhost:8000/api/create-profile', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        supabase_user_id: data.user.id,
        email: data.user.email
      })
    });

    const profileResult = await profileCheckResponse.json();
    console.log('🔍 LOGIN: Profile creation response:', profileResult);

    if (profileCheckResponse.ok) {
      console.log('✅ LOGIN: Profile created successfully');
    } else {
      console.log('⚠️ LOGIN: Profile creation failed:', profileResult);
    }
  } catch (profileError) {
    console.log('⚠️ LOGIN: Could not create profile:', profileError.message);
    // Continue with login even if profile creation fails
  }

  // Use the modular HTML file instead of the original one
    const filePath = path.join(__dirname, "public", "index.html");

    fs.readFile(filePath, "utf8", (err, html) => {
       if (err) {
         console.error("Error: index.html could not be loaded!", err);
         return res.status(500).send("Server error: index.html not found.");
       }


     const modifiedHtml = html.replace("{{userEmail}}", data.user.email);
     res.send(modifiedHtml);
   });
});

app.get("/logout", (req, res) => {
  res.clearCookie("access_token");
  res.redirect("/");
});

// Prevent direct access to index.html - redirect to login
app.get("/index.html", (req, res) => {
  res.redirect("/");
});

app.get("/auth-status", async (req, res) => {
  const token = req.cookies.access_token;
  if (!token) {
    return res.json({ authenticated: false });
  }

  try {
    const { data, error } = await supabase.auth.getUser(token);
    if (error) {
      return res.json({ authenticated: false });
    }
    res.json({ authenticated: true, email: data.user.email });
  } catch (error) {
    res.json({ authenticated: false });
  }
});

// API proxy endpoints for FastAPI backend
app.post("/api/update-profile", async (req, res) => {
  try {
    console.log('🔄 PROXY: Forwarding profile update to FastAPI');

    // Get the authorization token from cookies
    const token = req.cookies.supabase_token || req.cookies.access_token;
    if (!token) {
      console.error('❌ PROXY ERROR: No authorization token found');
      return res.status(401).json({ success: false, message: 'No authorization token' });
    }

    const response = await fetch('http://host.docker.internal:8000/api/update-profile', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(req.body)
    });

    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    console.error('❌ PROXY ERROR: Failed to forward profile update:', error.message);
    res.status(500).json({ success: false, message: 'Failed to update profile' });
  }
});

// API proxy endpoints for FastAPI backend
app.post("/api/goals", async (req, res) => {
  try {
    console.log('🔄 PROXY: Forwarding goals update to FastAPI');

    // Get the authorization token from cookies
    const token = req.cookies.supabase_token || req.cookies.access_token;
    if (!token) {
      console.error('❌ PROXY ERROR: No authorization token found');
      return res.status(401).json({ success: false, message: 'No authorization token' });
    }

    const response = await fetch('http://host.docker.internal:8000/api/goals', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(req.body)
    });

    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    console.error('❌ PROXY ERROR: Failed to forward goals update:', error.message);
    res.status(500).json({ success: false, message: 'Failed to update goals' });
  }
});

// API proxy endpoints for FastAPI backend
app.post("/api/task-done", async (req, res) => {
  try {
    console.log('🔄 PROXY: Forwarding task status update to FastAPI');

    // Get the authorization token from cookies
    const token = req.cookies.supabase_token || req.cookies.access_token;
    if (!token) {
      console.error('❌ PROXY ERROR: No authorization token found');
      return res.status(401).json({ success: false, message: 'No authorization token' });
    }

    const response = await fetch('http://host.docker.internal:8000/api/task-done', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(req.body)
    });

    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    console.error('❌ PROXY ERROR: Failed to forward task status update:', error.message);
    res.status(500).json({ success: false, message: 'Failed to update task status' });
  }
});

// Profile and goal updates removed - now handled by FastAPI backend

// Debug endpoints removed - no longer needed

// Serve static files (CSS, JS, images, etc.) AFTER authentication routes
app.use(express.static("public"));
app.use('/src', express.static('src'));
app.use('/assets', express.static('src/assets'));

// Catch-all route to prevent direct file access - redirect to login
app.get("*", (req, res) => {
  // For HTML files or unknown routes, redirect to login
  if (req.path.includes('.html') || !req.path.includes('/')) {
    return res.redirect("/");
  }

  // For other routes (like API endpoints), return 404
  res.status(404).send("Not Found");
});

app.listen(PORT, () => console.log(`Server running on http://localhost:${PORT}`));
