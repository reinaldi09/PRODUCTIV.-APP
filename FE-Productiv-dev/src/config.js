// ======== CONFIG ========
const EP = {
//   tasks: 'http://host.docker.internal:8000/api/tasks',
//   profile: 'http://host.docker.internal:8000/api/profile',
//   goals: 'http://host.docker.internal:8000/api/goals',
//   addTask: 'http://host.docker.internal:8000/api/add-task',
//   feedback: 'http://host.docker.internal:8000/api/feedback',
//   aiSuggest: 'http://host.docker.internal:8000/api/add-task',
//   updateTaskStatus: 'http://host.docker.internal:8000/api/task-done',
  updateProfile: '/api/update-profile',
  tasks: 'http://localhost:8000/api/tasks',
  profile: 'http://localhost:8000/api/profile',
  goals: 'http://localhost:8000/api/goals',
  addTask: 'http://localhost:8000/api/add-task',
  feedback: 'http://localhost:8000/api/feedback',
  aiSuggest: 'http://localhost:8000/api/add-task',
  updateTaskStatus: '/api/task-done',
  updateDueDate: 'http://localhost:8000/api/update-due-date',
//   updateProfile: 'http://localhost:8000/api/update-profile'
};

// Initialize Supabase client for frontend
// Using dynamic import to avoid module issues
let supabase = null;
(async () => {
  try {
    const { createClient } = await import('https://esm.sh/@supabase/supabase-js@2');
    // const supabaseUrl = 'https://trcozurolmtvxpkqiwhd.supabase.co';
    // const supabaseKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRyY296dXJvbG10dnhwa3Fpd2hkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAzNjcxODgsImV4cCI6MjA3NTk0MzE4OH0.uL1HEsgh5i9gSj1apZCoLXXplI5Ub8Yxoj9zYEtzwsI';
    const supabaseUrl="https://hadtpwpkkdngjocodevd.supabase.co"
    const supabaseKey="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImhhZHRwd3Bra2RuZ2pvY29kZXZkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAzNjY0NDgsImV4cCI6MjA3NTk0MjQ0OH0.5BXMOzK7czG98yaHV3bPYIE1VB7t1m2z49hS_SRWY1w"
    supabase = createClient(supabaseUrl, supabaseKey);
    console.log('Supabase client initialized');
  } catch (error) {
    console.error('Failed to initialize Supabase:', error);
  }
})();