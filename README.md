# Girl & Clover

A 2D side-scrolling adventure game built with Pygame where a girl finds herself trapped inside a mysterious game world, accompanied by a mysterious clover companion.

## 🎮 Game Description

"Girl & Clover" is an atmospheric adventure game that tells the story of a girl who was endlessly playing games, always chasing victory. After growing tired and bored, she joins forces with a friend to create something new and exciting. However, she suddenly finds herself pulled inside the game itself, unaware that her friend designed this world as a test of patience, growth, and selflessness.

The game features:
- **Multiple scenes**: Menu, cutscene, dialogue, and gameplay
- **Character animations**: Walking, jumping, and idle animations for both characters
- **Parallax backgrounds**: Multi-layered scrolling backgrounds for depth
- **Interactive dialogue system**: Story-driven conversations between the girl and clover
- **Atmospheric audio**: Background music and sound effects
- **Smooth controls**: Responsive movement and jumping mechanics

## 🚀 Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Setup
1. Clone or download this repository
2. Navigate to the project directory
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 How to Play

### Controls
- **Arrow Keys**: Move left/right
- **Spacebar**: Jump
- **D Key**: Trigger dialogue (during gameplay)
- **Enter/Left Click**: Advance dialogue/cutscenes
- **Mouse**: Navigate menu and interact with dialogue

### Gameplay
1. **Start Menu**: Choose to play or quit
2. **Cutscene**: Watch the story introduction
3. **Initial Dialogue**: Experience the girl's confusion
4. **Intro Animation**: Watch the girl and clover enter the world
5. **Main Gameplay**: Explore the side-scrolling world
6. **Dialogue System**: Press D to interact with the clover companion

## 📁 Project Structure

```
Project/
├── assets/                 # Game assets
│   ├── *.png              # Character sprites and backgrounds
│   ├── *.wav              # Sound effects
│   ├── *.mp3              # Background music
│   └── font.ttf           # Game font
├── main.py                # Main game code
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Asset Categories
- **Character Sprites**: Girl and clover animations (idle, walk, jump, backwalk)
- **Backgrounds**: Multi-layered parallax backgrounds
- **Audio**: Background music, sound effects, and UI sounds
- **UI Elements**: Menu backgrounds and portraits

## 🎨 Game Features

### Scene Management
- **SceneBase Class**: Base class for all game scenes
- **MenuScene**: Main menu with play/quit options
- **CutsceneScene**: Story introduction with text reveal
- **InitialSelfDialogueScene**: Girl's initial confusion
- **IntroAnimationScene**: Character entrance animation
- **GameplayScene**: Main game world with movement and dialogue

### Character System
- **Girl Character**: Main protagonist with full animation set
- **Clover Companion**: Mysterious character that follows the girl
- **Mirrored Movement**: Clover mimics the girl's actions exactly

### Audio System
- **Background Music**: Different tracks for each scene
- **Sound Effects**: Jump, walk, and UI interaction sounds
- **Audio Fallbacks**: Graceful handling of missing audio files

## 🔧 Technical Details

- **Engine**: Pygame 2.5.0+
- **Resolution**: 800x480 pixels
- **Frame Rate**: 60 FPS
- **Architecture**: Scene-based state management
- **Asset Loading**: Graceful fallbacks for missing files

## 🐛 Troubleshooting

### Common Issues
1. **Missing Assets**: The game will use colored rectangles as fallbacks
2. **Audio Issues**: Game continues without audio if files are missing
3. **Performance**: Ensure your system can handle 60 FPS

### File Requirements
- All asset files should be in the `assets/` folder
- Supported formats: PNG (images), WAV (sound effects), MP3 (music)

## 🤝 Contributing

This is a personal project, but suggestions and feedback are welcome!

## 📄 License

This project is for educational and personal use.

## 🎵 Credits

- **Game Design**: Original concept and implementation
- **Assets**: Custom pixel art and audio (see assets folder)
- **Engine**: Built with Pygame

---

Enjoy your journey through the mysterious game world! 🌿
