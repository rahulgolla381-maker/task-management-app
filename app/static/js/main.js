document.addEventListener('DOMContentLoaded', function() {
    // === Dark Mode Logic ===
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : null;
    
    // Function to apply theme
    function applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        
        // Update Icon
        if (themeIcon) {
            if (theme === 'dark') {
                themeIcon.className = 'bi bi-sun-fill';
            } else {
                themeIcon.className = 'bi bi-moon-fill';
            }
        }
        
        // Dispatch custom event for charts to redraw if needed
        window.dispatchEvent(new CustomEvent('themeChanged', { detail: { theme: theme } }));
    }
    
    // Initial theme load
    const savedTheme = localStorage.getItem('theme') || 'light';
    applyTheme(savedTheme);
    
    // Toggle theme click handler
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', function() {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            applyTheme(newTheme);
        });
    }

    // === Mobile Sidebar Toggle ===
    const toggleSidebarBtn = document.getElementById('toggle-sidebar');
    const sidebar = document.getElementById('sidebar');
    
    if (toggleSidebarBtn && sidebar) {
        toggleSidebarBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            sidebar.classList.toggle('show');
        });
        
        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', function(e) {
            if (window.innerWidth < 992 && sidebar.classList.contains('show')) {
                if (!sidebar.contains(e.target) && e.target !== toggleSidebarBtn) {
                    sidebar.classList.remove('show');
                }
            }
        });
    }

    // === Edit Task Modal Data Auto-fill ===
    const editButtons = document.querySelectorAll('.edit-task-btn');
    const editForm = document.getElementById('editTaskForm');
    
    if (editButtons.length > 0 && editForm) {
        editButtons.forEach(button => {
            button.addEventListener('click', function() {
                const id = this.getAttribute('data-id');
                const title = this.getAttribute('data-title');
                const description = this.getAttribute('data-description');
                const priority = this.getAttribute('data-priority');
                const category = this.getAttribute('data-category');
                const dueDate = this.getAttribute('data-due-date');
                const status = this.getAttribute('data-status');
                
                // Set form action URL
                editForm.action = `/tasks/update/${id}`;
                
                // Populate input fields
                document.getElementById('edit_title').value = title;
                document.getElementById('edit_description').value = description;
                document.getElementById('edit_priority').value = priority;
                document.getElementById('edit_category').value = category;
                document.getElementById('edit_due_date').value = dueDate;
                document.getElementById('edit_status').value = status;
            });
        });
    }

    // === Dashboard Charts initialization ===
    const statusChartCanvas = document.getElementById('statusChart');
    const priorityChartCanvas = document.getElementById('priorityChart');
    
    if (statusChartCanvas && priorityChartCanvas) {
        // Fetch values from dataset attributes
        const completedCount = parseInt(statusChartCanvas.dataset.completed || 0);
        const pendingCount = parseInt(statusChartCanvas.dataset.pending || 0);
        
        const lowCount = parseInt(priorityChartCanvas.dataset.low || 0);
        const mediumCount = parseInt(priorityChartCanvas.dataset.medium || 0);
        const highCount = parseInt(priorityChartCanvas.dataset.high || 0);
        
        let statusChart, priorityChart;
        
        function getChartColors(theme) {
            const isDark = theme === 'dark';
            return {
                text: isDark ? '#94a3b8' : '#64748b',
                grid: isDark ? '#1e293b' : '#e2e8f0',
                completed: '#10b981',
                pending: '#f59e0b',
                low: '#10b981',
                medium: '#f59e0b',
                high: '#ef4444'
            };
        }
        
        function renderCharts(theme) {
            const colors = getChartColors(theme);
            
            // Destroy existing instances if updating
            if (statusChart) statusChart.destroy();
            if (priorityChart) priorityChart.destroy();
            
            // Render Status Pie/Doughnut Chart
            statusChart = new Chart(statusChartCanvas, {
                type: 'doughnut',
                data: {
                    labels: ['Completed', 'Pending'],
                    datasets: [{
                        data: [completedCount, pendingCount],
                        backgroundColor: [colors.completed, colors.pending],
                        borderWidth: theme === 'dark' ? 2 : 1,
                        borderColor: theme === 'dark' ? '#131a2c' : '#ffffff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: colors.text,
                                font: {
                                    family: 'Outfit',
                                    size: 13
                                }
                            }
                        }
                    },
                    cutout: '65%'
                }
            });
            
            // Render Priority Bar Chart
            priorityChart = new Chart(priorityChartCanvas, {
                type: 'bar',
                data: {
                    labels: ['Low', 'Medium', 'High'],
                    datasets: [{
                        label: 'Tasks Count',
                        data: [lowCount, mediumCount, highCount],
                        backgroundColor: [colors.low, colors.medium, colors.high],
                        borderRadius: 6,
                        maxBarThickness: 45
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            },
                            ticks: {
                                color: colors.text,
                                font: {
                                    family: 'Outfit'
                                }
                            }
                        },
                        y: {
                            grid: {
                                color: colors.grid
                            },
                            ticks: {
                                color: colors.text,
                                stepSize: 1,
                                font: {
                                    family: 'Outfit'
                                }
                            }
                        }
                    }
                }
            });
        }
        
        // Initial render
        renderCharts(savedTheme);
        
        // Listen to theme switches to update chart labels & grids colors
        window.addEventListener('themeChanged', function(e) {
            renderCharts(e.detail.theme);
        });
    }
});
