import tkinter as tk
from tkinter import ttk
import math
import random
import tank

class TankGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Fish Tank Simulation")
        
        # Create the tank simulation
        self.tank = tank.tank()
        self.tank.add_school(15)  # Start with 15 fish
        
        # Set window size based on tank size plus control panel space
        control_panel_width = 300  # Approximate width for control panel
        padding = 50  # Extra padding for window chrome and spacing
        window_width = self.tank.width + control_panel_width + padding
        window_height = max(self.tank.height + padding, 700)  # Ensure minimum height for controls
        self.root.geometry(f"{window_width}x{window_height}")
        
        # Animation variables - Initialize these first!
        self.is_running = False
        self.animation_speed = 50  # milliseconds between updates
        self.fish_objects = []  # Store canvas objects for fish
        self.trail_objects = []  # Store canvas objects for trails
        self.show_trails = tk.BooleanVar(value=False)
        self.show_vectors = tk.BooleanVar(value=False)
        self.show_targets = tk.BooleanVar(value=True)
        self.highlight_leaders = tk.BooleanVar(value=True)
        self.trail_length = 20
        self.fish_trails = {}  # Store trail points for each fish
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Control panel
        self.create_control_panel(main_frame)
        
        # Canvas for tank visualization
        self.canvas = tk.Canvas(
            main_frame, 
            width=self.tank.width, 
            height=self.tank.height, 
            bg='lightblue',
            relief=tk.SUNKEN,
            borderwidth=2
        )
        self.canvas.grid(row=0, column=1, padx=(10, 0), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Bind mouse click to set new targets
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # Bind canvas resize event to update simulation size
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        
        # Colors for different schools
        self.school_colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink']
        
        # Initialize school selector
        self._last_selected_school = ""
        self.update_school_selector()
        
        # Start the animation
        self.update_animation()
        
    def create_control_panel(self, parent):
        # Control panel frame
        control_frame = ttk.Frame(parent, padding="5")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(control_frame, text="Tank Controls", font=('Arial', 12, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Start/Stop button
        self.start_stop_btn = ttk.Button(
            control_frame, 
            text="Start", 
            command=self.toggle_simulation
        )
        self.start_stop_btn.grid(row=1, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # Speed control
        ttk.Label(control_frame, text="Speed:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.speed_var = tk.IntVar(value=200 - self.animation_speed)  # Invert the value so right = faster
        speed_scale = ttk.Scale(
            control_frame, 
            from_=0, 
            to=190, 
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            command=self.update_speed
        )
        speed_scale.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # Add school button
        ttk.Button(
            control_frame, 
            text="Add School (5 fish)", 
            command=lambda: self.add_school(5)
        ).grid(row=3, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # School selector for adding fish
        ttk.Label(control_frame, text="Select School:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.selected_school = tk.StringVar()
        self.school_combo = ttk.Combobox(
            control_frame,
            textvariable=self.selected_school,
            state="readonly",
            width=15
        )
        self.school_combo.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # Bind school selection change to update parameter controls
        self.school_combo.bind("<<ComboboxSelected>>", self.on_school_selected)
        
        # Add single fish button
        ttk.Button(
            control_frame, 
            text="Add Fish to Selected School", 
            command=self.add_single_fish
        ).grid(row=5, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # Remove single fish button
        ttk.Button(
            control_frame, 
            text="Remove Fish from Selected School", 
            command=self.remove_single_fish
        ).grid(row=6, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # Clear all button
        ttk.Button(
            control_frame, 
            text="Clear All Fish", 
            command=self.clear_all_fish
        ).grid(row=7, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # Trail checkbox
        trail_check = ttk.Checkbutton(
            control_frame, 
            text="Show Trails", 
            variable=self.show_trails,
            command=self.toggle_trails
        )
        trail_check.grid(row=8, column=0, columnspan=2, pady=2, sticky=tk.W)
        
        # Vector checkbox
        vector_check = ttk.Checkbutton(
            control_frame, 
            text="Show Velocity Vectors", 
            variable=self.show_vectors
        )
        vector_check.grid(row=9, column=0, columnspan=2, pady=2, sticky=tk.W)
        
        # Targets checkbox
        targets_check = ttk.Checkbutton(
            control_frame, 
            text="Show School Targets", 
            variable=self.show_targets
        )
        targets_check.grid(row=10, column=0, columnspan=2, pady=2, sticky=tk.W)
        
        # Leaders checkbox
        leaders_check = ttk.Checkbutton(
            control_frame, 
            text="Highlight Leaders", 
            variable=self.highlight_leaders
        )
        leaders_check.grid(row=11, column=0, columnspan=2, pady=2, sticky=tk.W)
        
        # School Parameters Section
        params_label = ttk.Label(control_frame, text="School Parameters", font=('Arial', 10, 'bold'))
        params_label.grid(row=12, column=0, columnspan=2, pady=(10, 5))
        
        # Parameters frame
        self.params_frame = ttk.Frame(control_frame)
        self.params_frame.grid(row=13, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        # Create parameter controls
        self.create_parameter_controls()
        
        # Statistics
        stats_label = ttk.Label(control_frame, text="Statistics", font=('Arial', 10, 'bold'))
        stats_label.grid(row=14, column=0, columnspan=2, pady=(10, 5))
        
        self.stats_text = tk.Text(control_frame, height=8, width=25, font=('Courier', 9))
        stats_scrollbar = ttk.Scrollbar(control_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        self.stats_text.grid(row=15, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        stats_scrollbar.grid(row=15, column=2, sticky=(tk.N, tk.S))
        
        # Configure column weights
        control_frame.columnconfigure(1, weight=1)
        control_frame.rowconfigure(15, weight=1)
    
    def toggle_simulation(self):
        self.is_running = not self.is_running
        self.start_stop_btn.config(text="Stop" if self.is_running else "Start")
    
    def update_speed(self, value):
        # Invert the value so that right = faster (lower delay)
        self.animation_speed = 200 - int(float(value))
    
    def add_school(self, fish_count):
        self.tank.add_school(fish_count)
        # Initialize positions for new fish randomly within tank bounds
        new_school = self.tank.schools[-1]
        for fish in new_school.all_fish:
            fish.x = random.uniform(50, self.tank.width - 50)
            fish.y = random.uniform(50, self.tank.height - 50)
        
        # Update the school selector
        self.update_school_selector()
    
    def add_single_fish(self):
        if not self.tank.schools:
            return
        
        # Get selected school index
        selected_text = self.selected_school.get()
        if not selected_text:
            return
            
        try:
            # Extract school index from the selection text (e.g., "School 1 (red)" -> 0)
            school_index = int(selected_text.split()[1]) - 1
            if 0 <= school_index < len(self.tank.schools):
                selected_school = self.tank.schools[school_index]
                
                # Add a follower fish (not a leader unless it's the first fish in the school)
                is_leader = len(selected_school.all_fish) == 0
                selected_school.add_fish(is_leader)
                
                # Position the new fish randomly
                new_fish = selected_school.all_fish[-1]
                new_fish.x = random.uniform(50, self.tank.width - 50)
                new_fish.y = random.uniform(50, self.tank.height - 50)
        except (ValueError, IndexError):
            # Fallback to first school if parsing fails
            if self.tank.schools:
                is_leader = len(self.tank.schools[0].all_fish) == 0
                self.tank.schools[0].add_fish(is_leader)
                new_fish = self.tank.schools[0].all_fish[-1]
                new_fish.x = random.uniform(50, self.tank.width - 50)
                new_fish.y = random.uniform(50, self.tank.height - 50)
    
    def remove_single_fish(self):
        if not self.tank.schools:
            return
        
        # Get selected school index
        selected_text = self.selected_school.get()
        if not selected_text:
            return
            
        try:
            # Extract school index from the selection text
            school_index = int(selected_text.split()[1]) - 1
            if 0 <= school_index < len(self.tank.schools):
                selected_school = self.tank.schools[school_index]
                
                if selected_school.all_fish:
                    # Remove the last fish (non-leader if possible)
                    fish_to_remove = None
                    
                    # Try to remove a non-leader first
                    for fish in reversed(selected_school.all_fish):
                        if not fish.leader:
                            fish_to_remove = fish
                            break
                    
                    # If no non-leaders, remove the last fish (even if it's a leader)
                    if fish_to_remove is None:
                        fish_to_remove = selected_school.all_fish[-1]
                    
                    selected_school.all_fish.remove(fish_to_remove)
                    
                    # If we removed the only leader and there are still fish, assign a new leader
                    if fish_to_remove.leader and selected_school.all_fish:
                        selected_school.all_fish[0].leader = True
                        
                    # Remove empty schools
                    if not selected_school.all_fish:
                        self.tank.schools.remove(selected_school)
                        
        except (ValueError, IndexError):
            # Fallback to removing from first school if parsing fails
            if self.tank.schools and self.tank.schools[0].all_fish:
                fish_to_remove = self.tank.schools[0].all_fish[-1]
                self.tank.schools[0].all_fish.remove(fish_to_remove)
                
                if fish_to_remove.leader and self.tank.schools[0].all_fish:
                    self.tank.schools[0].all_fish[0].leader = True
                    
                if not self.tank.schools[0].all_fish:
                    self.tank.schools.remove(self.tank.schools[0])
    
    def clear_all_fish(self):
        self.tank.schools.clear()
        self.fish_trails.clear()
        self.clear_canvas()
        
        # Update the school selector
        self.update_school_selector()
    
    def randomize_targets(self):
        """Set random targets for all schools"""
        import random
        for school in self.tank.schools:
            new_x = random.uniform(50, self.tank.width - 50)
            new_y = random.uniform(50, self.tank.height - 50)
            school.school_target = (new_x, new_y)
    
    def assign_new_leaders(self):
        """Randomly assign new leaders to all schools"""
        import random
        for school in self.tank.schools:
            if school.all_fish:
                # Remove leadership from all fish
                for fish in school.all_fish:
                    fish.leader = False
                
                # Randomly select a new leader
                new_leader = random.choice(school.all_fish)
                new_leader.leader = True
    
    def update_school_selector(self):
        """Update the school selector dropdown with current schools"""
        # Remember the currently selected school index
        current_selection = self.selected_school.get()
        current_school_index = None
        
        if current_selection:
            try:
                current_school_index = int(current_selection.split()[1]) - 1
            except (ValueError, IndexError):
                current_school_index = None
        
        school_options = []
        for i, school in enumerate(self.tank.schools):
            color = self.school_colors[i % len(self.school_colors)]
            fish_count = len(school.all_fish)
            school_options.append(f"School {i+1} ({color}) - {fish_count} fish")
        
        self.school_combo['values'] = school_options
        
        # Try to maintain the same school selection
        if school_options:
            if current_school_index is not None and 0 <= current_school_index < len(school_options):
                # Keep the same school selected (just update the fish count)
                self.selected_school.set(school_options[current_school_index])
            elif not self.selected_school.get():
                # Only set default if nothing was selected before
                self.selected_school.set(school_options[0])
            elif current_school_index is not None and current_school_index >= len(school_options):
                # If the selected school was removed, select the last available school
                self.selected_school.set(school_options[-1])
        else:
            # No schools available, clear selection
            self.selected_school.set("")
        
        # Only update parameter controls if the selection actually changed
        if hasattr(self, 'params_frame') and hasattr(self, '_last_selected_school'):
            current_selection = self.selected_school.get()
            if current_selection != self._last_selected_school:
                self.create_parameter_controls()
                self._last_selected_school = current_selection
        elif hasattr(self, 'params_frame'):
            self.create_parameter_controls()
            self._last_selected_school = self.selected_school.get()
    
    def toggle_trails(self):
        if not self.show_trails.get():
            # Clear existing trails
            for trail_objects in self.trail_objects:
                for obj in trail_objects:
                    self.canvas.delete(obj)
            self.trail_objects.clear()
            self.fish_trails.clear()
    
    def clear_canvas(self):
        self.canvas.delete("all")
        self.fish_objects.clear()
        self.trail_objects.clear()
        self.fish_trails.clear()
    
    def update_animation(self):
        if self.is_running:
            # Update tank simulation
            self.tank.update()
            
            # Keep fish within bounds
            self.keep_fish_in_bounds()
        
        # Clear previous drawings
        self.canvas.delete("fish")
        self.canvas.delete("vector")
        self.canvas.delete("target")
        
        # Draw trails if enabled
        if self.show_trails.get():
            self.update_trails()
        
        # Draw fish and vectors
        self.draw_fish()
        
        # Draw school targets if enabled
        if self.show_targets.get():
            self.draw_targets()
        
        # Update statistics
        self.update_statistics()
        
        # Update school selector less frequently to reduce flashing
        if not hasattr(self, '_update_counter'):
            self._update_counter = 0
        self._update_counter += 1
        
        # Only update school selector every 10 frames to reduce flashing
        if self._update_counter % 10 == 0:
            self.update_school_selector()
        
        # Schedule next update
        self.root.after(self.animation_speed, self.update_animation)
    
    def keep_fish_in_bounds(self):
        margin = 10
        for school_fish in self.tank.schools:
            for fish in school_fish.all_fish:
                # Bounce off walls
                if fish.x < margin or fish.x > self.tank.width - margin:
                    fish.dx *= -0.8
                    fish.x = max(margin, min(self.tank.width - margin, fish.x))
                
                if fish.y < margin or fish.y > self.tank.height - margin:
                    fish.dy *= -0.8
                    fish.y = max(margin, min(self.tank.height - margin, fish.y))
    
    def update_trails(self):
        # Clear old trail objects
        for trail_objects in self.trail_objects:
            for obj in trail_objects:
                self.canvas.delete(obj)
        self.trail_objects.clear()
        
        # Update trail positions and draw new trails
        for school_idx, school in enumerate(self.tank.schools):
            color = self.school_colors[school_idx % len(self.school_colors)]
            
            for fish_idx, fish in enumerate(school.all_fish):
                fish_id = f"{school_idx}_{fish_idx}"
                
                # Initialize trail if needed
                if fish_id not in self.fish_trails:
                    self.fish_trails[fish_id] = []
                
                # Add current position to trail
                self.fish_trails[fish_id].append((fish.x, fish.y))
                
                # Keep trail length limited
                if len(self.fish_trails[fish_id]) > self.trail_length:
                    self.fish_trails[fish_id].pop(0)
                
                # Draw trail
                trail_points = self.fish_trails[fish_id]
                trail_objects = []
                
                if len(trail_points) > 1:
                    for i in range(1, len(trail_points)):
                        alpha = i / len(trail_points)  # Fade effect
                        x1, y1 = trail_points[i-1]
                        x2, y2 = trail_points[i]
                        
                        # Create a lighter version of the color for trails
                        trail_obj = self.canvas.create_line(
                            x1, y1, x2, y2,
                            fill=color,
                            width=1,
                            tags="trail"
                        )
                        trail_objects.append(trail_obj)
                
                self.trail_objects.append(trail_objects)
    
    def draw_fish(self):
        for school_idx, school in enumerate(self.tank.schools):
            color = self.school_colors[school_idx % len(self.school_colors)]
            
            for fish in school.all_fish:
                x, y = fish.x, fish.y
                
                # Determine if this is a leader and if we should highlight it
                is_leader = fish.leader
                highlight = is_leader and self.highlight_leaders.get()
                
                # Draw fish as a small circle with direction indicator
                fish_size = 6 if highlight else 4
                outline_width = 3 if highlight else 1
                outline_color = 'gold' if highlight else 'black'
                
                fish_obj = self.canvas.create_oval(
                    x - fish_size, y - fish_size,
                    x + fish_size, y + fish_size,
                    fill=color,
                    outline=outline_color,
                    width=outline_width,
                    tags="fish"
                )
                
                # Draw leader crown/star if highlighting leaders
                if highlight:
                    # Draw a star above the leader fish
                    star_size = 3
                    star_y = y - fish_size - 8
                    
                    # Create star points
                    star_points = []
                    for i in range(5):
                        angle = (i * 4 * math.pi / 5) - (math.pi / 2)  # Start at top
                        outer_x = x + math.cos(angle) * star_size
                        outer_y = star_y + math.sin(angle) * star_size
                        star_points.extend([outer_x, outer_y])
                        
                        # Inner point
                        inner_angle = angle + (2 * math.pi / 10)
                        inner_x = x + math.cos(inner_angle) * (star_size * 0.5)
                        inner_y = star_y + math.sin(inner_angle) * (star_size * 0.5)
                        star_points.extend([inner_x, inner_y])
                    
                    self.canvas.create_polygon(
                        star_points,
                        fill='gold',
                        outline='darkorange',
                        width=1,
                        tags="fish"
                    )
                
                # Draw direction indicator (small line showing velocity direction)
                angle = fish.get_angle()
                line_length = 10 if highlight else 8
                line_width = 3 if highlight else 2
                end_x = x + math.cos(angle) * line_length
                end_y = y + math.sin(angle) * line_length
                
                direction_obj = self.canvas.create_line(
                    x, y, end_x, end_y,
                    fill='black',
                    width=line_width,
                    tags="fish"
                )
                
                # Draw velocity vector if enabled
                if self.show_vectors.get():
                    dx, dy = fish.get_velocity()
                    vector_scale = 20
                    vector_end_x = x + dx * vector_scale
                    vector_end_y = y + dy * vector_scale
                    
                    vector_color = 'orange' if highlight else 'gray'
                    vector_width = 2 if highlight else 1
                    
                    vector_obj = self.canvas.create_line(
                        x, y, vector_end_x, vector_end_y,
                        fill=vector_color,
                        width=vector_width,
                        arrow=tk.LAST,
                        arrowshape=(8, 8, 3),
                        tags="vector"
                    )
    
    def draw_targets(self):
        for school_idx, school in enumerate(self.tank.schools):
            color = self.school_colors[school_idx % len(self.school_colors)]
            target_x, target_y = school.school_target
            
            # Draw target as a larger circle with cross-hairs
            target_size = 8
            
            # Draw outer circle
            self.canvas.create_oval(
                target_x - target_size, target_y - target_size,
                target_x + target_size, target_y + target_size,
                outline=color,
                width=2,
                fill='',
                tags="target"
            )
            
            # Draw cross-hairs
            self.canvas.create_line(
                target_x - target_size, target_y,
                target_x + target_size, target_y,
                fill=color,
                width=2,
                tags="target"
            )
            self.canvas.create_line(
                target_x, target_y - target_size,
                target_x, target_y + target_size,
                fill=color,
                width=2,
                tags="target"
            )
            
            # Draw line from school center to target
            if school.all_fish:
                center_x, center_y = school.calculate_center_of_mass()
                self.canvas.create_line(
                    center_x, center_y, target_x, target_y,
                    fill=color,
                    width=1,
                    dash=(5, 5),  # Dashed line
                    tags="target"
                )
    
    def on_canvas_click(self, event):
        """Handle mouse clicks on the canvas to set new school targets"""
        x, y = event.x, event.y
        
        # Set target for the first school, or cycle through schools on subsequent clicks
        if self.tank.schools:
            # Find the school whose target is closest to the click, or use the first school
            school_to_update = self.tank.schools[0]
            
            # If there are multiple schools, find the one with the closest current target
            if len(self.tank.schools) > 1:
                min_distance = float('inf')
                for school in self.tank.schools:
                    target_x, target_y = school.school_target
                    distance = math.sqrt((x - target_x)**2 + (y - target_y)**2)
                    if distance < min_distance:
                        min_distance = distance
                        school_to_update = school
            
            # Set new target
            school_to_update.school_target = (x, y)
            print(f"New target set at ({x}, {y}) for school")
    
    def on_canvas_resize(self, event):
        """Handle canvas resize events to update simulation size"""
        # Only handle resize events for the canvas itself (not child widgets)
        if event.widget != self.canvas:
            return
            
        new_width = event.width
        new_height = event.height
        
        # Only update if size actually changed
        if new_width != self.tank.width or new_height != self.tank.height:
            old_width = self.tank.width
            old_height = self.tank.height
            
            # Update tank dimensions
            self.tank.width = new_width
            self.tank.height = new_height
            
            # Adjust fish positions if they're now outside the new bounds
            margin = 10
            for school in self.tank.schools:
                for fish in school.all_fish:
                    # Scale fish positions proportionally if shrinking
                    if new_width < old_width or new_height < old_height:
                        fish.x = (fish.x / old_width) * new_width
                        fish.y = (fish.y / old_height) * new_height
                    
                    # Ensure fish stay within bounds
                    fish.x = max(margin, min(new_width - margin, fish.x))
                    fish.y = max(margin, min(new_height - margin, fish.y))
                
                # Update school targets to stay within new bounds
                target_x, target_y = school.school_target
                if new_width < old_width or new_height < old_height:
                    # Scale targets proportionally
                    target_x = (target_x / old_width) * new_width
                    target_y = (target_y / old_height) * new_height
                
                # Ensure targets stay within bounds
                target_x = max(margin, min(new_width - margin, target_x))
                target_y = max(margin, min(new_height - margin, target_y))
                school.school_target = (target_x, target_y)
            
            print(f"Tank size updated: {old_width}x{old_height} -> {new_width}x{new_height}")
    
    def create_parameter_controls(self):
        """Create parameter adjustment controls for the selected school"""
        # Clear existing controls
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        
        # Get currently selected school
        selected_text = self.selected_school.get()
        if not selected_text or not self.tank.schools:
            ttk.Label(self.params_frame, text="Select a school to adjust parameters").pack()
            return
        
        try:
            school_index = int(selected_text.split()[1]) - 1
            if 0 <= school_index < len(self.tank.schools):
                school = self.tank.schools[school_index]
                
                # Create parameter sliders
                params = [
                    ("Target Weight", "target_weight", 0.0, 0.1, 0.001),
                    ("Leader Weight", "leader_weight", 0.0, 0.2, 0.001),
                    ("Nearest Weight", "nearest_weight", 0.0, 0.5, 0.01),
                    ("Nearest Count", "nearest_count", 1, 10, 1),
                    ("Spacing Weight", "spacing_weight", 0, 50, 1)
                ]
                
                self.param_vars = {}  # Store variables for each parameter
                
                for i, (label, attr, min_val, max_val, resolution) in enumerate(params):
                    frame = ttk.Frame(self.params_frame)
                    frame.pack(fill=tk.X, pady=2)
                    
                    ttk.Label(frame, text=f"{label}:", width=12).pack(side=tk.LEFT)
                    
                    current_val = getattr(school, attr)
                    
                    # Use appropriate variable type
                    if attr == "nearest_count":
                        var = tk.IntVar(value=int(current_val))
                    else:
                        var = tk.DoubleVar(value=float(current_val))
                    
                    self.param_vars[f"{school_index}_{attr}"] = var
                    
                    # Create scale with better resolution and continuous updates
                    scale = ttk.Scale(
                        frame,
                        from_=min_val,
                        to=max_val,
                        orient=tk.HORIZONTAL,
                        variable=var,
                        command=lambda val, s=school, a=attr, v=var: self.update_parameter(s, a, v)
                    )
                    scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
                    
                    # Value display label
                    if attr == "nearest_count":
                        value_label = ttk.Label(frame, text=f"{int(current_val)}", width=8)
                    else:
                        value_label = ttk.Label(frame, text=f"{current_val:.3f}", width=8)
                    value_label.pack(side=tk.RIGHT)
                    
                    # Store reference to label and variable for updates
                    setattr(scale, 'value_label', value_label)
                    setattr(scale, 'param_attr', attr)
                    setattr(scale, 'var', var)
                    
                    # Track when sliders are being used
                    scale._being_dragged = False
                
                # Add reset button
                reset_button = ttk.Button(
                    self.params_frame, 
                    text="Reset to Defaults", 
                    command=lambda: self.reset_school_parameters(school_index)
                )
                reset_button.pack(pady=(10, 0))
                    
        except (ValueError, IndexError):
            ttk.Label(self.params_frame, text="Invalid school selection").pack()
    
    def on_school_selected(self, event):
        """Handle school selection change"""
        self.create_parameter_controls()
    
    def update_parameter(self, school, attr, var):
        """Update a school parameter and its display label"""
        try:
            new_val = var.get()
            
            # Convert to appropriate type
            if attr == "nearest_count":
                new_val = int(new_val)
            else:
                new_val = float(new_val)
            
            # Set the new value
            setattr(school, attr, new_val)
            
            # Find and update the corresponding label
            for widget in self.params_frame.winfo_children():
                for child in widget.winfo_children():
                    if hasattr(child, 'param_attr') and child.param_attr == attr:
                        if hasattr(child, 'value_label'):
                            if attr == "nearest_count":
                                child.value_label.config(text=f"{int(new_val)}")
                            else:
                                child.value_label.config(text=f"{new_val:.3f}")
                        break
        except (ValueError, AttributeError):
            pass  # Ignore errors during updates
    
    def update_parameter_values_only(self):
        """Update parameter control values without recreating the interface"""
        selected_text = self.selected_school.get()
        if not selected_text or not self.tank.schools:
            return
            
        try:
            school_index = int(selected_text.split()[1]) - 1
            if 0 <= school_index < len(self.tank.schools):
                school = self.tank.schools[school_index]
                
                # Update slider values and labels without recreating
                for widget in self.params_frame.winfo_children():
                    for child in widget.winfo_children():
                        if hasattr(child, 'param_attr'):
                            attr = child.param_attr
                            current_val = getattr(school, attr)
                            
                            # Update the scale value
                            if hasattr(child, 'var'):
                                child.var.set(current_val)
                            
                            # Update the display label
                            if hasattr(child, 'value_label'):
                                if attr == "nearest_count":
                                    child.value_label.config(text=f"{int(current_val)}")
                                else:
                                    child.value_label.config(text=f"{current_val:.3f}")
        except (ValueError, IndexError, AttributeError):
            pass
    
    def reset_school_parameters(self, school_index):
        """Reset school parameters to default values"""
        if 0 <= school_index < len(self.tank.schools):
            school = self.tank.schools[school_index]
            
            # Reset to default values
            school.target_weight = 0.02
            school.leader_weight = 0.05
            school.nearest_weight = 0.1
            school.nearest_count = 3
            school.spacing_weight = 10
            
            # Refresh the parameter controls to show new values
            self.create_parameter_controls()
    
    def update_statistics(self):
        self.stats_text.delete(1.0, tk.END)
        
        stats = []
        stats.append("=== FISH TANK STATS ===\n")
        stats.append(f"Tank Size: {self.tank.width} x {self.tank.height}\n")
        stats.append("(Resize window to change tank size)\n")
        stats.append(f"Number of Schools: {len(self.tank.schools)}\n")
        
        total_fish = sum(len(school.all_fish) for school in self.tank.schools)
        stats.append(f"Total Fish: {total_fish}\n\n")
        
        for i, school in enumerate(self.tank.schools):
            color = self.school_colors[i % len(self.school_colors)]
            stats.append(f"--- School {i+1} ({color}) ---\n")
            stats.append(f"Fish Count: {len(school.all_fish)}\n")
            
            # Count leaders and followers
            leaders = [f for f in school.all_fish if f.leader]
            followers = [f for f in school.all_fish if not f.leader]
            stats.append(f"Leaders: {len(leaders)}, Followers: {len(followers)}\n")
            
            # Show school target
            target_x, target_y = school.school_target
            stats.append(f"Target: ({target_x:.1f}, {target_y:.1f})\n")
            
            if school.all_fish:
                center_x, center_y = school.calculate_center_of_mass()
                avg_dx, avg_dy = school.calculate_average_velocity()
                avg_speed = math.sqrt(avg_dx**2 + avg_dy**2)
                
                stats.append(f"Center: ({center_x:.1f}, {center_y:.1f})\n")
                stats.append(f"Avg Velocity: ({avg_dx:.2f}, {avg_dy:.2f})\n")
                stats.append(f"Avg Speed: {avg_speed:.2f}\n")
                
                # Calculate distance to target
                distance_to_target = math.sqrt((center_x - target_x)**2 + (center_y - target_y)**2)
                stats.append(f"Distance to Target: {distance_to_target:.1f}\n")
                
                # Show leader position if there is one
                if leaders:
                    leader = leaders[0]  # Get the first leader
                    leader_x, leader_y = leader.get_position()
                    stats.append(f"Leader Position: ({leader_x:.1f}, {leader_y:.1f})\n")
                    
                    # Distance from leader to target
                    leader_to_target = math.sqrt((leader_x - target_x)**2 + (leader_y - target_y)**2)
                    stats.append(f"Leader to Target: {leader_to_target:.1f}\n")
                
                # Calculate spread (standard deviation of positions)
                positions = [fish.get_position() for fish in school.all_fish]
                if len(positions) > 1:
                    avg_x = sum(pos[0] for pos in positions) / len(positions)
                    avg_y = sum(pos[1] for pos in positions) / len(positions)
                    spread = math.sqrt(sum((pos[0] - avg_x)**2 + (pos[1] - avg_y)**2 for pos in positions) / len(positions))
                    stats.append(f"Spread: {spread:.1f}\n")
                
                # Show current parameters for selected school
                selected_text = self.selected_school.get()
                if selected_text:
                    try:
                        selected_index = int(selected_text.split()[1]) - 1
                        if selected_index == i:  # This is the selected school
                            stats.append("--- Parameters ---\n")
                            stats.append(f"Target Wt: {school.target_weight:.3f}\n")
                            stats.append(f"Leader Wt: {school.leader_weight:.3f}\n")
                            stats.append(f"Nearest Wt: {school.nearest_weight:.3f}\n")
                            stats.append(f"Nearest Ct: {school.nearest_count}\n")
                            stats.append(f"Spacing Wt: {school.spacing_weight:.1f}\n")
                    except (ValueError, IndexError):
                        pass
            
            stats.append("\n")
        
        self.stats_text.insert(1.0, ''.join(stats))

def main():
    root = tk.Tk()
    app = TankGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
