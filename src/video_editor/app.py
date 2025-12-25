"""
An accessible video and audio editor for Windows and macOS
"""

import asyncio
from pathlib import Path
import toga
from toga.style.pack import COLUMN, ROW, Pack


class AccessibleVideoEditor(toga.App):
    def startup(self):
        """Construct and show the Toga application."""
        # Initialize state
        self.current_video_path = None
        self.video_list = []  # For merge functionality

        # Create main content box
        main_box = toga.Box(style=Pack(direction=COLUMN, margin=10))

        # Add all UI sections
        main_box.add(self.create_file_selection_section())
        main_box.add(toga.Divider(style=Pack(margin=5)))
        main_box.add(self.create_trim_section())
        main_box.add(toga.Divider(style=Pack(margin=5)))
        main_box.add(self.create_merge_section())
        main_box.add(toga.Divider(style=Pack(margin=5)))
        main_box.add(self.create_export_section())
        main_box.add(toga.Divider(style=Pack(margin=5)))
        main_box.add(self.create_status_section())

        # Create and show main window
        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = main_box
        self.main_window.show()

    def create_file_selection_section(self):
        """Create the file selection UI section."""
        section = toga.Box(style=Pack(direction=COLUMN, margin=5))

        # Title
        title = toga.Label(
            "Input Video File",
            style=Pack(margin=(0, 0, 5, 0), font_weight='bold')
        )

        # File input row
        file_row = toga.Box(style=Pack(direction=ROW, margin=5))

        self.file_input = toga.TextInput(
            readonly=True,
            placeholder="No file selected",
            style=Pack(flex=1, margin_right=5)
        )

        browse_btn = toga.Button(
            "Browse for Video",
            on_press=self.select_input_file,
            style=Pack(width=150)
        )

        file_row.add(self.file_input)
        file_row.add(browse_btn)

        section.add(title)
        section.add(file_row)

        return section

    def create_trim_section(self):
        """Create the trim/cut controls section."""
        section = toga.Box(style=Pack(direction=COLUMN, margin=5))

        # Title
        title = toga.Label(
            "Trim Video",
            style=Pack(margin=(0, 0, 5, 0), font_weight='bold')
        )

        # Time inputs row
        time_row = toga.Box(style=Pack(direction=ROW, margin=5))

        # Start time
        start_label = toga.Label(
            "Start Time (seconds):",
            style=Pack(margin_right=5, width=150)
        )
        self.start_time_input = toga.TextInput(
            placeholder="0",
            style=Pack(width=100, margin_right=20)
        )

        # End time
        end_label = toga.Label(
            "End Time (seconds):",
            style=Pack(margin_right=5, width=150)
        )
        self.end_time_input = toga.TextInput(
            placeholder="10",
            style=Pack(width=100, margin_right=20)
        )

        time_row.add(start_label)
        time_row.add(self.start_time_input)
        time_row.add(end_label)
        time_row.add(self.end_time_input)

        # Trim button
        trim_btn = toga.Button(
            "Apply Trim",
            on_press=self.trim_video,
            style=Pack(margin=5, width=150)
        )

        section.add(title)
        section.add(time_row)
        section.add(trim_btn)

        return section

    def create_merge_section(self):
        """Create the merge videos section."""
        section = toga.Box(style=Pack(direction=COLUMN, margin=5))

        # Title
        title = toga.Label(
            "Merge Videos",
            style=Pack(margin=(0, 0, 5, 0), font_weight='bold')
        )

        # Table to show videos in merge list
        self.merge_table = toga.Table(
            headings=["Video File"],
            data=[],
            style=Pack(height=150)
        )

        # Buttons row
        button_row = toga.Box(style=Pack(direction=ROW, margin=5))

        add_btn = toga.Button(
            "Add Video to List",
            on_press=self.add_video_to_merge,
            style=Pack(margin_right=5)
        )

        remove_btn = toga.Button(
            "Remove Selected",
            on_press=self.remove_video_from_merge,
            style=Pack(margin_right=5)
        )

        merge_btn = toga.Button(
            "Merge All Videos",
            on_press=self.merge_videos,
            style=Pack(margin_right=5)
        )

        button_row.add(add_btn)
        button_row.add(remove_btn)
        button_row.add(merge_btn)

        section.add(title)
        section.add(self.merge_table)
        section.add(button_row)

        return section

    def create_export_section(self):
        """Create the export controls section."""
        section = toga.Box(style=Pack(direction=COLUMN, margin=5))

        # Title
        title = toga.Label(
            "Export Video",
            style=Pack(margin=(0, 0, 5, 0), font_weight='bold')
        )

        # Output file row
        output_row = toga.Box(style=Pack(direction=ROW, margin=5))

        self.output_input = toga.TextInput(
            placeholder="Output file path (optional - auto-generated if empty)",
            style=Pack(flex=1, margin_right=5)
        )

        browse_output_btn = toga.Button(
            "Browse Save Location",
            on_press=self.select_output_file,
            style=Pack(width=180)
        )

        output_row.add(self.output_input)
        output_row.add(browse_output_btn)

        section.add(title)
        section.add(output_row)

        return section

    def create_status_section(self):
        """Create the status/progress section."""
        section = toga.Box(style=Pack(direction=COLUMN, margin=5))

        # Title
        title = toga.Label(
            "Status",
            style=Pack(margin=(0, 0, 5, 0), font_weight='bold')
        )

        # Status label
        self.status_label = toga.Label(
            "Ready. Please select a video file to begin.",
            style=Pack(margin=5)
        )

        section.add(title)
        section.add(self.status_label)

        return section

    # Event Handlers

    async def select_input_file(self, widget):
        """Handle file selection for input video."""
        try:
            file_path = await self.main_window.open_file_dialog(
                title="Select Video File",
                file_types=['mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv']
            )
            if file_path:
                self.current_video_path = file_path
                self.file_input.value = str(file_path)
                self.status_label.value = f"Loaded: {file_path.name}"
        except Exception as e:
            self.status_label.value = f"Error selecting file: {str(e)}"

    async def select_output_file(self, widget):
        """Handle file selection for output video."""
        try:
            file_path = await self.main_window.save_file_dialog(
                title="Save Video As",
                suggested_filename="output.mp4",
                file_types=['mp4']
            )
            if file_path:
                self.output_input.value = str(file_path)
        except Exception as e:
            self.status_label.value = f"Error selecting output location: {str(e)}"

    async def trim_video(self, widget):
        """Handle trim video operation."""
        if not self.current_video_path:
            self.status_label.value = "Error: Please select a video file first"
            return

        try:
            # Validate inputs
            start_time = float(self.start_time_input.value or "0")
            end_time_value = self.end_time_input.value

            if not end_time_value:
                self.status_label.value = "Error: Please specify end time"
                return

            end_time = float(end_time_value)

            if start_time >= end_time:
                self.status_label.value = "Error: Start time must be less than end time"
                return

            if start_time < 0:
                self.status_label.value = "Error: Start time cannot be negative"
                return

            self.status_label.value = "Trimming video... Please wait."

            # Run MoviePy in background thread
            result = await asyncio.to_thread(
                self._trim_video_sync,
                self.current_video_path,
                start_time,
                end_time
            )

            self.status_label.value = f"Trim complete! Saved to: {result}"
        except ValueError:
            self.status_label.value = "Error: Please enter valid numeric values for time"
        except Exception as e:
            self.status_label.value = f"Error trimming video: {str(e)}"

    def _trim_video_sync(self, input_path, start, end):
        """Synchronous trim operation using MoviePy."""
        try:
            from moviepy.editor import VideoFileClip
        except ImportError:
            raise ImportError("MoviePy is not installed. Please install it first.")

        video = VideoFileClip(str(input_path))
        trimmed = video.subclip(start, end)

        # Generate output path
        output_path = input_path.parent / f"{input_path.stem}_trimmed_{int(start)}_to_{int(end)}.mp4"

        trimmed.write_videofile(str(output_path), codec='libx264', audio_codec='aac')

        video.close()
        trimmed.close()

        return output_path

    async def add_video_to_merge(self, widget):
        """Add a video to the merge list."""
        try:
            file_path = await self.main_window.open_file_dialog(
                title="Select Video to Add",
                file_types=['mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv']
            )
            if file_path:
                self.video_list.append(file_path)
                # Update table
                self.merge_table.data.append((str(file_path.name),))
                self.status_label.value = f"Added {file_path.name} to merge list ({len(self.video_list)} videos)"
        except Exception as e:
            self.status_label.value = f"Error adding video: {str(e)}"

    async def remove_video_from_merge(self, widget):
        """Remove selected video from merge list."""
        try:
            if self.merge_table.selection:
                selected_row = self.merge_table.selection
                # Find index
                index = self.merge_table.data.index(selected_row)
                # Remove from list and table
                self.video_list.pop(index)
                self.merge_table.data.remove(selected_row)
                self.status_label.value = f"Removed video from merge list ({len(self.video_list)} videos remaining)"
            else:
                self.status_label.value = "Please select a video to remove"
        except Exception as e:
            self.status_label.value = f"Error removing video: {str(e)}"

    async def merge_videos(self, widget):
        """Merge all videos in the list."""
        if len(self.video_list) < 2:
            self.status_label.value = "Error: Need at least 2 videos to merge"
            return

        try:
            self.status_label.value = f"Merging {len(self.video_list)} videos... This may take a while."

            # Determine output path
            if self.output_input.value:
                output_path = Path(self.output_input.value)
            else:
                output_path = self.video_list[0].parent / "merged_output.mp4"

            result = await asyncio.to_thread(
                self._merge_videos_sync,
                self.video_list,
                output_path
            )

            self.status_label.value = f"Merge complete! Saved to: {result}"
        except Exception as e:
            self.status_label.value = f"Error merging videos: {str(e)}"

    def _merge_videos_sync(self, video_paths, output_path):
        """Synchronous merge operation using MoviePy."""
        try:
            from moviepy.editor import VideoFileClip, concatenate_videoclips
        except ImportError:
            raise ImportError("MoviePy is not installed. Please install it first.")

        clips = [VideoFileClip(str(path)) for path in video_paths]
        final = concatenate_videoclips(clips)

        final.write_videofile(str(output_path), codec='libx264', audio_codec='aac')

        for clip in clips:
            clip.close()
        final.close()

        return output_path


def main():
    return AccessibleVideoEditor()
