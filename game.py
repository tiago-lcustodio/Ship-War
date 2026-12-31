import pygame
from password_system import GameProgress

from game_data import LEVELS

from systems.sound_manager import SoundManager

from scenes.menu_scene import MenuScene
from scenes.audio_scene import AudioScene
from scenes.password_scene import PasswordScene
from scenes.briefing_scene import BriefingScene
from scenes.level_scene import LevelScene
from scenes.market_scene import MarketScene
from scenes.map_scene import MapScene
from scenes.loadout_scene import LoadoutScene
from scenes.ending_choice_scene import EndingChoiceScene
from scenes.ending_scene import EndingScene


class Game:

    def __init__(self, screen):

        self.screen = screen

        self.running = True

        self.sound = SoundManager()

        self.progress = GameProgress()

        self.current_scene = None

        self.show_menu()


    # =====================================================
    # SCENE
    # =====================================================

    def change_scene(self, scene):

        self.current_scene = scene
        self._update_audio_context()


    # =====================================================
    # MENU
    # =====================================================

    def show_menu(self):

        self.change_scene(
            MenuScene(self)
        )


    # =====================================================
    # NEW GAME
    # =====================================================

    def show_audio(self):
        self.change_scene(AudioScene(self))

    def new_game(self):

        self.progress = GameProgress(

            next_level=1,

            money=0,

            max_hp=3,

            continues=0,

            flags=0,

            nav_core_parts=0,

            completed_mask=0,

            # Terra conhecida desde o início.
            discovered_mask=1,

            nav_chips=0,

            ship_id=0,

            equipped_primary=0,

            equipped_secondary=0,

            equipped_defense=0,

            # Pulse I.
            owned_primary_mask=1,

            owned_secondary_mask=0,

            owned_defense_mask=0,

            # Classic Saucer.
            owned_ships_mask=1
        )

        self.show_briefing(1)


    # =====================================================
    # PASSWORD
    # =====================================================

    def show_password_screen(self):

        self.change_scene(
            PasswordScene(self)
        )


    def resume_progress(self, progress):

        self.progress = progress

        # Password recuperado leva ao mapa.
        self.show_map()


    # =====================================================
    # MAP
    # =====================================================

    def show_map(self):

        self.change_scene(
            MapScene(self)
        )


    # =====================================================
    # LOADOUT
    # =====================================================

    def show_loadout(self):

        self.change_scene(
            LoadoutScene(self)
        )


    # =====================================================
    # START LOCATION
    # =====================================================

    def start_location(self, level_number):

        self.progress.next_level = level_number

        # Missão já concluída:
        # replay pula briefing.
        if self.progress.is_completed(
            level_number
        ):

            self.launch_level(
                level_number
            )

        else:

            self.show_briefing(
                level_number
            )


    # =====================================================
    # BRIEFING
    # =====================================================

    def show_briefing(self, level_number):

        self.progress.next_level = (
            level_number
        )

        self.change_scene(
            BriefingScene(
                self,
                level_number
            )
        )


    # =====================================================
    # LEVEL
    # =====================================================

    def launch_level(self, level_number):

        self.progress.next_level = (
            level_number
        )

        self.change_scene(
            LevelScene(

                game=self,

                progress=self.progress,

                level_config=LEVELS[
                    level_number
                ]
            )
        )


    # =====================================================
    # MARKET
    # =====================================================

    def show_market(self, market_id):

        self.change_scene(
            MarketScene(
                self,
                market_id
            )
        )


    # =====================================================
    # LEVEL COMPLETE
    # =====================================================

    def after_level_complete(
        self,
        completed_level,
        first_clear
    ):

        # Apenas a campanha principal
        # leva ao final.
        #
        # Venus/Uranus/Neptune/Pluto
        # nunca interferem nisso.
        if (
            completed_level == 10

            and first_clear
        ):

            # A fase 10 exige a terceira peça
            # dentro do próprio LevelScene.
            self.show_ending_choice()

            return

        self.show_map()


    # Mantido caso alguma scene antiga
    # ainda use este método.
    def continue_after_level(
        self,
        completed_level,
        target_level=None
    ):

        self.show_map()


    # =====================================================
    # ENDINGS
    # =====================================================

    def show_ending_choice(self):

        self.change_scene(
            EndingChoiceScene(self)
        )


    def show_ending(self, ending_type):

        self.change_scene(
            EndingScene(
                self,
                ending_type
            )
        )


    # =====================================================
    # MAIN LOOP INTERFACE
    # =====================================================

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN and event.key == pygame.K_F10:
            self.sound.toggle_mute()
            return
        if self.current_scene:
            previous = self.current_scene
            def selection_state(scene):
                return tuple(getattr(scene,k,None) for k in ("selected","item_index","category_index","pause_selected","selected_location"))
            selection = selection_state(previous)
            was_paused=getattr(previous,"paused",False)
            self.current_scene.handle_event(
                event
            )
            if previous is self.current_scene and getattr(previous,"paused",False)!=was_paused:
                self.sound.play("resume" if was_paused else "pause")
            if previous is not self.current_scene and not isinstance(self.current_scene, LevelScene):
                self.sound.play("confirm")
            elif selection != selection_state(previous):
                self.sound.play("select")

    def _update_audio_context(self):
        scene = self.current_scene
        if scene is None: return
        name = type(scene).__name__
        if name == "LevelScene":
            boss = scene.boss_spawned and not scene.boss_defeated
            progress = min(1., scene.level_timer/max(1.,scene.config["duration"]))
            intensity = .4 + .5*progress
            if scene.paused: intensity = .12
            if boss: intensity = 1. if not scene.paused else .12
            key = "boss" if boss else f"level_{scene.level_number}"
            if scene.state == "dying": key, intensity = "defeat", .12
            elif scene.paused: key, intensity = "pause", .10
        else:
            key, intensity = {
                "MenuScene": ("menu",.48), "AudioScene": ("audio",.24),
                "PasswordScene": ("password",.22), "MapScene": ("map",.25),
                "BriefingScene": ("briefing",.20), "MarketScene": (f"market_{getattr(scene,'post',{}).get('location',4)}",.40),
                "LoadoutScene": ("loadout",.22), "GameOverScene": ("game_over",.12),
                "LevelCompleteScene": ("victory",.48), "ComingSoonScene": ("coming_soon",.25), "EndingChoiceScene": ("ending_choice",.20),
                "EndingScene": ("ending_leave" if getattr(scene,"ending_type",None)=="leave" else "ending_stay",.30),
            }.get(name,("map",.20))
            if name == "MapScene" and scene.moving: intensity=.55
        self.sound.set_context(key,intensity)
        # One likely destination only; current cue always has priority.
        predicted=None
        if name=="BriefingScene": predicted=f"level_{scene.level_number}"
        elif name=="MapScene":
            target=getattr(scene,"selected_location",None)
            if target in LEVELS: predicted=f"level_{target}"
        elif name=="MenuScene": predicted="briefing"
        elif name in ("MarketScene","LoadoutScene","LevelCompleteScene","PasswordScene"): predicted="map"
        elif name=="LevelScene" and scene.paused: predicted=f"level_{scene.level_number}"
        self.sound.prefetch(predicted)

    def update(self, dt):

        if self.current_scene:

            self.current_scene.update(
                dt
            )
        self._update_audio_context()
        self.sound.update(dt)


    def draw(self):

        if self.current_scene:

            self.current_scene.draw(
                self.screen
            )