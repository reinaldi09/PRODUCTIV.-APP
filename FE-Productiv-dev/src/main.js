// ======== STATE ========
let ALL_TASKS = [];
let OVERALL_CHART = null;

let userPekerjaan = null;
let userStatus = null;
let userName = null;

// Auto-refresh state
let autoRefreshEnabled = true;
let autoRefreshInterval = 60000; // 1 minute default
let autoRefreshTimer = null;
let lastDataHash = null;
let isRefreshing = false;

// ======== AUTO-REFRESH FUNCTIONS ========
function generateDataHash(tasks) {
  // Create a simple hash of the tasks data to detect changes
  const taskIds = tasks.map(t => t.task_id + t.status + t.due_date).sort().join('');
  let hash = 0;
  for (let i = 0; i < taskIds.length; i++) {
    const char = taskIds.charCodeAt(i);
    hash = ((hash << 5) - hash) + char;
    hash = hash & hash; // Convert to 32-bit integer
  }
  return hash.toString();
}

function updateRefreshButton() {
  const btn = $('.btn-toggle-auto-refresh');
  const icon = btn.querySelector('i');
  const text = btn.querySelector('span') || btn.childNodes[2];
  const indicator = $('#autoRefreshIndicator');

  if (autoRefreshEnabled) {
    btn.className = 'btn-toggle-auto-refresh px-4 py-2 bg-green-100 hover:bg-green-200 rounded-lg text-green-700 font-medium transition-colors';
    if (icon) icon.setAttribute('data-feather', 'pause');
    if (text) text.textContent = 'AUTO REFRESH: ON';
    else btn.innerHTML = '<i data-feather="pause" class="w-4 h-4 inline mr-2"></i>AUTO REFRESH: ON';

    // Show indicator when auto-refresh is enabled
    if (indicator) indicator.classList.remove('hidden');
  } else {
    btn.className = 'btn-toggle-auto-refresh px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-gray-700 font-medium transition-colors';
    if (icon) icon.setAttribute('data-feather', 'play');
    if (text) text.textContent = 'AUTO REFRESH: OFF';
    else btn.innerHTML = '<i data-feather="play" class="w-4 h-4 inline mr-2"></i>AUTO REFRESH: OFF';

    // Hide indicator when auto-refresh is disabled
    if (indicator) indicator.classList.add('hidden');
  }
  feather.replace();
}

function startAutoRefresh() {
  if (autoRefreshTimer) {
    clearInterval(autoRefreshTimer);
  }

  if (autoRefreshEnabled) {
    autoRefreshTimer = setInterval(async () => {
      if (!isRefreshing) {
        await autoRefresh();
      }
    }, autoRefreshInterval);
  }
}

function stopAutoRefresh() {
  if (autoRefreshTimer) {
    clearInterval(autoRefreshTimer);
    autoRefreshTimer = null;
    console.log('Auto-refresh stopped');
  }
}

async function autoRefresh() {
  if (isRefreshing) return;

  try {
    isRefreshing = true;

    // Show refresh indicator
    const indicator = $('#autoRefreshIndicator');
    if (indicator) indicator.classList.remove('hidden');

    // Fetch latest data
    const taskData = await fetchJSON(EP.tasks);

    if (!taskData || !Array.isArray(taskData.tasks)) {
      console.warn('Invalid data format received during auto-refresh');
      return;
    }

    let newTasks = taskData.tasks;

    // Convert FastAPI format to frontend format (same as loadAll)
    if (taskData && taskData.success && Array.isArray(taskData.tasks)) {
      newTasks = taskData.tasks.map(task => ({
        task_id: task.id || `T${task.id || Math.random().toString(36).substr(2, 6).toUpperCase()}`,
        task_name: task.task_name,
        due_date: task.due_date,
        category: 'Priority', // Default category
        reasoning: task.reason || task.ai_reasoning || '',
        priority_score: task.score || 50, // Use score from backend as priority_score
        status: task.status === true ? 'done' : task.status === false ? 'pending' : (task.status || 'pending'), // Convert boolean to string status
        created_at: task.created_at,
        updated_at: task.updated_at
      }));
    }

    // Preserve reasoning and other fields from existing tasks during auto-refresh
    if (ALL_TASKS && ALL_TASKS.length > 0) {
      newTasks = newTasks.map(newTask => {
        const existingTask = ALL_TASKS.find(t => t.task_id === newTask.task_id);
        if (existingTask) {
          // Preserve reasoning if new data doesn't have it or it's empty
          if (existingTask.reasoning && (!newTask.reasoning || newTask.reasoning.trim() === '')) {
            newTask.reasoning = existingTask.reasoning;
          }
          // Preserve other fields that might be missing
          if (!newTask.category && existingTask.category) {
            newTask.category = existingTask.category;
          }
          if (!newTask.priority_score && existingTask.priority_score) {
            newTask.priority_score = existingTask.priority_score;
          }
        }
        return newTask;
      });
    }

    const newDataHash = generateDataHash(newTasks);

    // Only update if data has changed
    if (lastDataHash !== newDataHash) {
      console.log('Data changed, updating dashboard...');
      ALL_TASKS = newTasks;
      lastDataHash = newDataHash;

      // Update all sections
      renderPriority(ALL_TASKS);
      renderReminder(ALL_TASKS);
      renderCharts(ALL_TASKS);
      renderCompleted(ALL_TASKS);
      renderOverdue(ALL_TASKS);

      // Update goals if data changed
      let goalsData = null;
      try {
        goalsData = await fetchJSON(EP.goals);

        // Server already returns data in the correct format: { goals: [...] }
        if (goalsData && goalsData.goals && Array.isArray(goalsData.goals)) {
          renderGoals(goalsData.goals);
        }
      } catch (goalsError) {
        console.error('Failed to refresh goals:', goalsError);
      }

      if (goalsData && goalsData.pekerjaan) {
        userPekerjaan = goalsData.pekerjaan;
      }
      if (goalsData && goalsData.status) {
        userStatus = goalsData.status;
      }

      try {
        const profileData = await fetchJSON(EP.profile);
        if (profileData && profileData.tasks && Array.isArray(profileData.tasks) && profileData.tasks.length > 0) {
          const profileInfo = profileData.tasks[0];
          if (userPekerjaan) profileInfo.category = userPekerjaan;
          // Don't override mental_problem with status from goals - they serve different purposes
          // Update localStorage
          const userProfileData = {
            job: profileInfo.category || 'Default',
            status: profileInfo.mental_problem || 'None',
            motivational_quote: profileInfo.motivational_quote,
            mental_problem: profileInfo.mental_problem,
            mental_solution: profileInfo.mental_solution
          };
          localStorage.setItem('userProfile', JSON.stringify(userProfileData));
          // Render profile
          renderProfile(profileData, userPekerjaan, userStatus);
        }
      } catch (profileError) {
        console.error('Failed to refresh profile:', profileError);
      }

      // Show subtle update notification
      toast('🔄 Dashboard updated', 1500);
    } else {
      console.log('No data changes detected');
    }

    // Update last refresh time
    updateLastRefreshTime();

  } catch (error) {
    console.error('Auto-refresh error:', error);
    // Don't show error toast for auto-refresh to avoid spam
  } finally {
    isRefreshing = false;
    // Hide refresh indicator
    const indicator = $('#autoRefreshIndicator');
    if (indicator) indicator.classList.add('hidden');
  }
}

function updateLastRefreshTime() {
  const now = new Date();
  const timeString = now.toLocaleTimeString('id-ID', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  });

  const timeElement = $('#lastRefreshTime');
  if (timeElement) {
    timeElement.textContent = `Last updated: ${timeString}`;
  }
}

function toggleAutoRefresh() {
  autoRefreshEnabled = !autoRefreshEnabled;

  if (autoRefreshEnabled) {
    startAutoRefresh();
    toast('🔄 Auto-refresh enabled');
  } else {
    stopAutoRefresh();
    toast('⏸️ Auto-refresh disabled');
  }

  updateRefreshButton();
}

function updateRefreshInterval() {
  const select = $('#refreshInterval');
  if (select) {
    autoRefreshInterval = parseInt(select.value);
    console.log(`Refresh interval updated to ${autoRefreshInterval/1000}s`);

    if (autoRefreshEnabled) {
      startAutoRefresh(); // Restart with new interval
      toast(`🔄 Interval set to ${autoRefreshInterval/1000}s`);
    }
  }
}

function updateGoalsGreeting() {
  console.log('Updating goals greeting, userName:', userName);
  const goalsTitle = $('#goalsTitle');
  console.log('Goals title element:', goalsTitle);
  if (goalsTitle) {
    const hour = new Date().getHours();
    let greeting = 'Good morning';

    if (hour >= 12 && hour < 17) {
      greeting = 'Good afternoon';
    } else if (hour >= 17) {
      greeting = 'Good evening';
    }

    const displayName = userName || 'there';
    console.log('Display name:', displayName);
    goalsTitle.innerHTML = `
      <i data-feather="target" class="w-5 h-5 text-purple-500 mr-2"></i>
      ${greeting}, ${displayName}! Here are your MAIN GOALS
    `;
    feather.replace();
    console.log('Goals greeting updated successfully');
  } else {
    console.log('Goals title element not found');
  }
}

// ======== FORM HANDLERS ========
function generateTaskId() {
  const timestamp = Date.now().toString(36).substring(-4); // Last 4 chars of timestamp
  const randomStr = Math.random().toString(36).substring(2, 4); // 2 random chars
  return `T${timestamp}${randomStr}`.toUpperCase();
}

// ======== MAIN LOAD FUNCTION ========
async function loadAll() {
  $('#todayStr').textContent = new Date().toLocaleDateString('id-ID', { weekday:'long', day:'2-digit', month:'long' });

  // Load user profile data from localStorage
  loadUserProfile();

  // Update goals greeting immediately after loading profile
  updateGoalsGreeting();

  // Show refresh indicator for manual refresh
  const indicator = $('#autoRefreshIndicator');
  if (indicator) indicator.classList.remove('hidden');


  try {
    const taskData = await fetchJSON(EP.tasks);

    // Handle FastAPI response format: { success: true, tasks: [...], total: N }
    let tasksArray = [];
    if (taskData && taskData.success && Array.isArray(taskData.tasks)) {
      // Convert FastAPI format to frontend format
      tasksArray = taskData.tasks.map(task => ({
        task_id: task.id || `T${task.id || Math.random().toString(36).substr(2, 6).toUpperCase()}`,
        task_name: task.task_name,
        due_date: task.due_date,
        category: 'Priority', // Default category
        reasoning: task.reason || task.ai_reasoning || '',
        priority_score: task.score || 50, // Use score from backend as priority_score
        status: task.status === true ? 'done' : task.status === false ? 'pending' : (task.status || 'pending'), // Convert boolean to string status
        created_at: task.created_at,
        updated_at: task.updated_at
      }));
    } else if (taskData && Array.isArray(taskData.tasks)) {
      // Fallback: handle old N8N format
      tasksArray = taskData.tasks;
    } else {
      // Fallback to demo data if no tasks
      tasksArray = [];
    }

    // Preserve reasoning field from existing tasks during auto-refresh
    if (ALL_TASKS && ALL_TASKS.length > 0) {
      tasksArray = tasksArray.map(newTask => {
        const existingTask = ALL_TASKS.find(t => t.task_id === newTask.task_id);
        if (existingTask) {
          // Preserve reasoning if new data doesn't have it or it's empty
          if (existingTask.reasoning && (!newTask.reasoning || newTask.reasoning.trim() === '')) {
            newTask.reasoning = existingTask.reasoning;
          }
          // Preserve other fields that might be missing
          if (!newTask.category && existingTask.category) {
            newTask.category = existingTask.category;
          }
          if (!newTask.priority_score && existingTask.priority_score) {
            newTask.priority_score = existingTask.priority_score;
          }
        }
        return newTask;
      });
    }

    if (!tasksArray || !Array.isArray(tasksArray)) {
      tasksArray = [
        {
          task_id: "T001",
          task_name: "Send 3 proposals to Upwork clients",
          due_date: new Date(Date.now() + 2 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
          category: "Priority",
          reasoning: "High urgency, direct impact on income",
          status: "pending",
          priority_score: 95
        },
        {
          task_id: "T002",
          task_name: "Complete project documentation",
          due_date: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
          category: "Other",
          reasoning: "Important for project handover",
          status: "pending",
          priority_score: 70
        }
      ];
    }

    ALL_TASKS = tasksArray;
    lastDataHash = generateDataHash(ALL_TASKS);

    renderPriority(ALL_TASKS);
    renderReminder(ALL_TASKS);
    renderCharts(ALL_TASKS);
    renderCompleted(ALL_TASKS);
    renderOverdue(ALL_TASKS);

    updateLastRefreshTime();

  } catch (e) {
    console.error('Failed to load tasks:', e);
    toast('Failed to load tasks: ' + e.message);
  }

  try {
    // Fetch goals from server
    const goalsData = await fetchJSON(EP.goals);

    // Server already returns data in the correct format: { goals: [...] }
    if (!goalsData || !goalsData.goals || !Array.isArray(goalsData.goals)) {
      renderGoals([]);
      return;
    }

    renderGoals(goalsData.goals);
    if (goalsData.pekerjaan) {
      userPekerjaan = goalsData.pekerjaan;
    }
    if (goalsData.status) {
      userStatus = goalsData.status;
    }
  } catch (e) {
    console.error('Failed to load goals:', e);
    toast('Failed to load goals: ' + e.message);
  }

  try {
    // Fetch profile data from server
    console.log('🔍 FRONTEND: Fetching profile from:', EP.profile);
    const profileData = await fetchJSON(EP.profile);
    console.log('🔍 FRONTEND: Profile data received:', profileData);

    // Server returns data in the format: { tasks: [{ category, ... }] }
    if (profileData && profileData.tasks && Array.isArray(profileData.tasks) && profileData.tasks.length > 0) {
      const profileInfo = profileData.tasks[0]; // Take first item
      console.log('🔍 FRONTEND: Profile info from server:', profileInfo);
      if (userPekerjaan) profileInfo.category = userPekerjaan;
      // Don't override mental_problem with status from goals - they serve different purposes

      // Update localStorage with server data
      const userProfileData = {
        name: profileInfo.name || 'User',
        job: profileInfo.category || 'Default',
        status: profileInfo.mental_problem || 'None',
        motivational_quote: profileInfo.motivational_quote,
        mental_problem: profileInfo.mental_problem,
        mental_solution: profileInfo.mental_solution
      };
      localStorage.setItem('userProfile', JSON.stringify(userProfileData));
      console.log('🔍 FRONTEND: Updated localStorage with:', userProfileData);

      // Update global variables
      userName = profileInfo.name;
      console.log('🔍 FRONTEND: Set userName to:', userName);


      // Render with server data
      console.log('🔍 FRONTEND: Calling renderProfile with server data');
      renderProfile(profileData, userPekerjaan, userStatus, userName); // Pass the full N8N data format

      // Update goals greeting after profile is loaded
      setTimeout(() => updateGoalsGreeting(), 100); // Small delay to ensure DOM is ready
    } else {
      console.log('🔍 FRONTEND: No profile data from server, using localStorage');
      // Fall back to localStorage data (already loaded by loadUserProfile())
    }
  } catch (e) {
    console.error('Failed to load profile from server:', e);
    // Profile will use localStorage data (already loaded by loadUserProfile())
  } finally {
    // Hide refresh indicator
    if (indicator) indicator.classList.add('hidden');
  }
}