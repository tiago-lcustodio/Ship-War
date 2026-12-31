import pygame
from rendering.interface_art import map_node, space_backdrop
from rendering.ships import ship_surface

from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT
)

from game_data import (
    MAP_LOCATIONS,
    MAP_CONNECTIONS,
    TRADING_POSTS
)


class MapScene:

    def __init__(self, game):

        self.game = game

        self.progress = (
            game.progress
        )

        self.current_location = (
            self.progress.next_level
        )

        # Segurança caso algum password
        # venha com localização inválida.
        if (
            self.current_location
            not in MAP_LOCATIONS
        ):

            self.current_location = 1

            self.progress.next_level = 1


        self.selected_location = (
            self.current_location
        )

        self.travel_target = None

        self.moving = False

        self.pending_market = False


        self.ship_position = (
            pygame.Vector2(
                MAP_LOCATIONS[
                    self.current_location
                ]["position"]
            )
        )

        self.travel_speed = 380


        # =================================================
        # FONTS
        # =================================================

        self.title_font = (
            pygame.font.SysFont(
                "couriernew",
                34,
                bold=True
            )
        )

        self.font = (
            pygame.font.SysFont(
                "couriernew",
                17,
                bold=True
            )
        )

        self.small_font = (
            pygame.font.SysFont(
                "couriernew",
                13,
                bold=True
            )
        )


        self.location_images = {level: map_node(level,40) for level in MAP_LOCATIONS}
        self.ship_image = ship_surface(self.progress.ship_id,30)
        self.background = space_backdrop(SCREEN_WIDTH,SCREEN_HEIGHT,51)


        # =================================================
        # CLICK AREAS
        # =================================================

        self.node_rects = {}

        self.market_rects = {}


        self.start_rect = pygame.Rect(
            430,
            600,
            250,
            44
        )

        self.market_button_rect = (
            pygame.Rect(
                40,
                600,
                175,
                44
            )
        )

        self.loadout_button_rect = (
            pygame.Rect(
                225,
                600,
                190,
                44
            )
        )


    # =====================================================
    # GRAPH
    # =====================================================

    def get_neighbors(self, location):

        neighbors = []

        for a, b in MAP_CONNECTIONS:

            if a == location:

                neighbors.append(b)

            elif b == location:

                neighbors.append(a)

        return neighbors


    def can_travel_to(self, target):

        if (
            target
            == self.current_location
        ):

            return True

        if not (
            self.progress
            .is_discovered(
                target
            )
        ):

            return False

        # O mapa continua exigindo
        # viagens entre nós conectados.
        return (
            target
            in self.get_neighbors(
                self.current_location
            )
        )


    # =====================================================
    # MARKET
    # =====================================================

    def get_market_at_location(
        self,
        location
    ):

        for (
            market_id,
            data
        ) in TRADING_POSTS.items():

            if (
                data["location"]
                == location
            ):

                return market_id

        return None


    # =====================================================
    # TRAVEL
    # =====================================================

    def start_travel(
        self,
        target,
        open_market=False
    ):

        if self.moving:
            return

        if not self.can_travel_to(
            target
        ):

            return

        # Já está ali.
        if (
            target
            == self.current_location
        ):

            self.selected_location = (
                target
            )

            if open_market:

                self.open_market()

            return


        self.travel_target = (
            target
        )

        self.pending_market = (
            open_market
        )

        self.moving = True
        self.game.sound.play("travel")


    def arrive(self):
        self.game.sound.play("arrive")

        self.current_location = (
            self.travel_target
        )

        self.selected_location = (
            self.current_location
        )

        self.progress.next_level = (
            self.current_location
        )

        self.travel_target = None

        self.moving = False


        if self.pending_market:

            self.pending_market = False

            self.open_market()


    # =====================================================
    # START LEVEL
    # =====================================================

    def start_level(self):

        if self.moving:
            return

        self.game.start_location(
            self.current_location
        )


    # =====================================================
    # MARKET
    # =====================================================

    def open_market(self):

        if self.moving:
            return

        market_id = (
            self.get_market_at_location(
                self.current_location
            )
        )

        if market_id:

            self.game.show_market(
                market_id
            )


    # =====================================================
    # EVENTS
    # =====================================================

    def handle_event(self, event):

        # =================================================
        # KEYBOARD
        # =================================================

        if (
            event.type
            == pygame.KEYDOWN
        ):

            if (
                event.key
                == pygame.K_RETURN
            ):

                self.start_level()

                return


            if (
                event.key
                == pygame.K_m
            ):

                self.open_market()

                return


            if (
                event.key
                == pygame.K_l
            ):

                if not self.moving:

                    self.game.show_loadout()

                return


            if (
                event.key
                == pygame.K_ESCAPE
            ):

                self.game.show_menu()

                return


        # =================================================
        # MOUSE
        # =================================================

        if (
            event.type
            == pygame.MOUSEBUTTONDOWN

            and event.button == 1
        ):

            if self.moving:
                return


            for location, rect in self.market_rects.items():
                if rect.collidepoint(event.pos):
                    self.start_travel(location, open_market=True)
                    return

            for location, rect in self.node_rects.items():
                if rect.collidepoint(event.pos):
                    self.start_travel(location)
                    return


            # =============================================
            # BOTTOM BUTTONS
            # =============================================

            if (
                self.start_rect
                .collidepoint(
                    event.pos
                )
            ):

                self.start_level()

                return


            if (
                self.market_button_rect
                .collidepoint(
                    event.pos
                )
            ):

                self.open_market()

                return


            if (
                self.loadout_button_rect
                .collidepoint(
                    event.pos
                )
            ):

                self.game.show_loadout()

                return


    # =====================================================
    # UPDATE
    # =====================================================

    def update(self, dt):

        if not self.moving:
            return


        destination = (
            pygame.Vector2(
                MAP_LOCATIONS[
                    self.travel_target
                ]["position"]
            )
        )


        difference = (
            destination
            - self.ship_position
        )


        distance = (
            difference.length()
        )


        step = (
            self.travel_speed
            * dt
        )


        if distance <= step:

            self.ship_position = (
                destination
            )

            self.arrive()

            return


        if distance > 0:

            self.ship_position += (

                difference.normalize()

                * step
            )


    def draw(self, screen):
        screen.blit(self.background,(0,0))
        d=pygame.draw
        title=self.title_font.render("SOLAR SYSTEM MAP",True,(245,220,150))
        screen.blit(title,title.get_rect(center=(SCREEN_WIDTH//2,29)))
        # Legend describes all route status colors, without exposing unrevealed nodes.
        legend=[("CURRENT",(242,198,101)),("COMPLETE",(101,211,167)),
                ("REACHABLE",(109,193,229)),("DISCOVERED",(95,119,139))]
        x=42
        for label,color in legend:
            d.circle(screen,color,(x,66),6,2)
            text=self.small_font.render(label,True,(188,207,214))
            screen.blit(text,(x+12,59))
            x+=166

        for a,b in MAP_CONNECTIONS:
            if not (self.progress.is_discovered(a) and self.progress.is_discovered(b)):
                continue
            pa,pb=MAP_LOCATIONS[a]["position"],MAP_LOCATIONS[b]["position"]
            complete=self.progress.is_completed(a) and self.progress.is_completed(b)
            nearby=self.current_location in (a,b)
            color=(72,158,131) if complete else (105,170,212) if nearby else (51,75,97)
            d.line(screen,(13,25,37),pa,pb,5)
            d.line(screen,color,pa,pb,2)

        self.node_rects.clear()
        self.market_rects.clear()
        for level,data in MAP_LOCATIONS.items():
            if not self.progress.is_discovered(level):
                continue
            pos=data["position"]
            current=level==self.current_location
            complete=self.progress.is_completed(level)
            accessible=self.can_travel_to(level)
            color=(242,198,101) if current else (101,211,167) if complete else (109,193,229) if accessible else (95,119,139)
            d.circle(screen,(13,24,36),pos,25)
            d.circle(screen,color,pos,25,3 if current else 2)
            if current:
                d.circle(screen,(242,198,101),pos,29,1)
            icon=self.location_images[level]
            screen.blit(icon,icon.get_rect(center=pos))
            node=pygame.Rect(0,0,50,50);node.center=pos
            self.node_rects[level]=node
            text=self.small_font.render(data["name"],True,(223,230,226))
            label=text.get_rect(center=(pos[0],pos[1]+35))
            label.clamp_ip(pygame.Rect(7,85,SCREEN_WIDTH-14,420))
            d.rect(screen,(10,20,32),label.inflate(8,4),border_radius=3)
            screen.blit(text,label)
            if self.get_market_at_location(level):
                badge=pygame.Rect(0,0,20,20)
                badge.center=(pos[0]+30,pos[1]-21)
                d.circle(screen,(224,179,89),badge.center,10)
                dollar=self.small_font.render("$",True,(21,30,36))
                screen.blit(dollar,dollar.get_rect(center=badge.center))
                self.market_rects[level]=badge

        # Keep the ship above the node, so a parked vessel never hides its planet.
        ship_pos=(round(self.ship_position.x),round(self.ship_position.y)-30)
        screen.blit(self.ship_image,self.ship_image.get_rect(center=ship_pos))

        panel=pygame.Rect(12,537,SCREEN_WIDTH-24,124)
        d.rect(screen,(15,30,41),panel,border_radius=8)
        d.rect(screen,(65,100,116),panel,1,border_radius=8)
        current_name=MAP_LOCATIONS[self.current_location]["name"]
        info=self.font.render("LOCATION: "+current_name,True,(162,226,209))
        screen.blit(info,(27,557))
        chips=self.small_font.render(f"NAV CHIPS: {self.progress.nav_chips}",True,(108,209,232))
        screen.blit(chips,chips.get_rect(topright=(693,559)))
        market=self.get_market_at_location(self.current_location)
        for rect,label,enabled in (
            (self.market_button_rect,"MARKET [M]" if market else "NO MARKET",bool(market)),
            (self.loadout_button_rect,"LOADOUT [L]",True),
            (self.start_rect,"START MISSION [ENTER]",True)):
            active=enabled and not self.moving
            d.rect(screen,(43,67,77) if active else (25,38,48),rect,border_radius=5)
            d.rect(screen,(105,153,165) if active else (50,68,79),rect,1,border_radius=5)
            text=self.small_font.render(label,True,(242,219,160) if active else (115,130,141))
            screen.blit(text,text.get_rect(center=rect.center))
