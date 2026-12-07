"""Gray-box layout of the house, yard and garage.

Run:  python3 tools/layout/house.py
Writes data/layout/<map>.json — one file per map (upstairs, main, basement, outside).

Everything is in 16 px tiles. North (top of the screen) is the backyard, south is the street.
Rooms are rectangles given as (x, y, w, h) INCLUDING their walls, so neighbours share a wall line.
In the 3/4 view every room's top wall shows its face (2 tiles tall), which is where windows go.

Tile letters in the output grid:
  ' ' nothing   . floor   # wall   = wall face   w window (in a wall face)   v window (in a thin wall)
  D  door/opening floor   S stairs   H house (outside map)   F fence   g grass   p paving   r road
"""
import json, os

FACE = 2  # wall-face rows under a room's top wall
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'layout')


class Map:
    def __init__(self, id, name, w, h, fill=' '):
        self.id, self.name, self.w, self.h = id, name, w, h
        self.g = [[fill] * w for _ in range(h)]
        self.rooms, self.objects, self.warps, self.labels = [], [], [], []
        self.spawns = {}

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x]

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.set(i, j, c)

    def room(self, name, x, y, w, h, top_wall=True, tint=0, label_at=None):
        """Walled room. Floor fills the inside; the top wall gets a face."""
        self.rect(x, y, w, h, '#')
        self.rect(x + 1, y + 1, w - 2, h - 2, '.')
        if top_wall:
            self.rect(x + 1, y + 1, w - 2, FACE, '=')
        self.rooms.append({'name': name, 'rect': [x, y, w, h], 'tint': tint})
        lx, ly = label_at if label_at else (x + w / 2, y + 1 + FACE + (h - 2 - FACE) / 2)
        self.labels.append({'text': name, 'x': lx, 'y': ly, 'kind': 'room'})

    def opening(self, x, y, w=1, h=1, c='.'):
        """Cut through a wall. On a horizontal wall, also cut the face below it."""
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.set(i, j, c)
                if h == 1:  # horizontal wall: clear the face rows underneath
                    for k in range(1, FACE + 1):
                        if self.get(i, j + k) == '=':
                            self.set(i, j + k, c)

    def door(self, x, y, horizontal=True):
        self.opening(x, y, 1, 1, 'D') if horizontal else self.set(x, y, 'D')

    def window(self, x, y, w=2, thin=False):
        """Window on a top wall (in its face) or, with thin=True, on a side/bottom wall."""
        for i in range(x, x + w):
            if thin:
                self.set(i, y, 'v')
            else:
                for k in range(1, FACE + 1):
                    self.set(i, y + k, 'w')

    def side_window(self, x, y, h=2):
        for j in range(y, y + h):
            self.set(x, j, 'v')

    def obj(self, name, x, y, w, h, solid=True, kind='thing'):
        self.objects.append({'name': name, 'rect': [x, y, w, h], 'solid': solid, 'kind': kind})

    def warp(self, x, y, w, h, to, spawn, name):
        self.warps.append({'name': name, 'rect': [x, y, w, h], 'to': to, 'spawn': spawn})

    def spawn(self, key, x, y, dir='down'):
        self.spawns[key] = {'x': x, 'y': y, 'dir': dir}

    def save(self):
        os.makedirs(OUT, exist_ok=True)
        data = {
            'id': self.id, 'name': self.name, 'tile': 16, 'size': [self.w, self.h],
            'grid': [''.join(r) for r in self.g],
            'rooms': self.rooms, 'labels': self.labels, 'objects': self.objects,
            'warps': self.warps, 'spawns': self.spawns,
        }
        with open(os.path.join(OUT, self.id + '.json'), 'w') as f:
            json.dump(data, f, indent=1)
        print('wrote', self.id, self.w, 'x', self.h)


# House footprint shared by all three floors: 37 x 28 tiles (walls included).
HW, HH = 37, 28
G = 13  # garage width; on the main floor the house sits to its right

# ---------------------------------------------------------------- upstairs
up = Map('upstairs', 'Upstairs', HW, HH)
up.room('Office', 0, 0, 13, 12, tint=1)
up.room('Sister’s room', 12, 0, 13, 12, tint=2)
up.room('My bedroom', 24, 0, 13, 12, tint=3)
up.room('Hallway', 0, 11, HW, 7, tint=0, label_at=(8, 15.5))
up.room('Master bedroom', 0, 17, 22, 11, tint=4, label_at=(15, 25))
up.room('Upstairs bathroom', 25, 17, 12, 11, tint=5)
# stairwell between the master bedroom and the bathroom, open to the hallway
up.room('Stairs down', 21, 17, 5, 11, top_wall=False, tint=6, label_at=(23.5, 26.2))
up.opening(22, 17, 3, 1)
up.rect(22, 19, 3, 7, 'S')
up.warp(22, 21, 3, 4, 'main', 'stairs_top', 'Stairs down')
up.spawn('stairs_top', 22.7, 17.3, 'up')
# doors onto the hallway
up.door(10, 11); up.door(14, 11); up.door(26, 11)
up.door(18, 17); up.door(27, 17)
# windows: backyard side (top) and street side (bottom)
for x in (5, 17, 29):
    up.window(x, 0)
up.window(6, 27, 4, thin=True); up.window(13, 27, 3, thin=True); up.window(30, 27, 2, thin=True)
# closets
up.obj('Closet', 1, 3, 3, 2, kind='closet')
up.obj('Closet', 21, 3, 3, 2, kind='closet')
up.obj('Closet', 33, 3, 3, 2, kind='closet')
up.obj('Linen closet', 30, 14, 3, 1, kind='closet')
up.obj('Closet', 1, 20, 4, 2, kind='closet')
# key furniture, only where it matters for the story
up.obj('Family computer', 6, 3, 4, 2, kind='key')
up.obj('Bed', 26, 3, 3, 4, kind='furniture')
up.obj('Bed', 14, 3, 3, 4, kind='furniture')
up.obj('Bed', 8, 20, 5, 4, kind='furniture')
up.obj('Tub', 33, 20, 3, 5, kind='furniture')
up.obj('Sink', 27, 20, 3, 1, kind='furniture')
up.obj('Toilet', 31, 20, 1, 1, kind='furniture')
up.spawn('bedroom', 29.5, 7.5, 'down')

# ---------------------------------------------------------------- main floor
M = Map('main', 'Main floor', G + HW, HH)
X = G  # house left edge
M.room('Garage', 0, 8, G + 1, 20, tint=7)
M.room('Kitchen', X + 0, 0, 16, 15, tint=1, label_at=(X + 4, 12.5))
M.room('Dining room', X + 0, 14, 16, 14, tint=2, label_at=(X + 7.5, 25))
M.room('Back entry', X + 15, 0, 5, 8, tint=6, label_at=(X + 17.5, 5.2))
M.room('Hallway', X + 15, 7, 5, 15, top_wall=False, tint=0, label_at=(X + 17.5, 11))
M.room('Living room', X + 19, 0, 18, 22, tint=3, label_at=(X + 29, 8))
M.room('Bathroom', X + 19, 9, 8, 7, tint=5)
M.room('Stairs up', X + 19, 15, 5, 7, top_wall=False, tint=6, label_at=(X + 21.5, 19.6))
M.room('Front entry', X + 15, 21, 22, 7, tint=0, label_at=(X + 30, 24.5))
# back entry flows into the hallway; the hallway and stairs flow into the front entry
M.opening(X + 16, 7, 3, 1)
M.opening(X + 16, 21, 3, 1)
M.opening(X + 20, 21, 3, 1)
M.rect(X + 20, 16, 3, 4, 'S')
M.warp(X + 20, 16, 3, 2, 'upstairs', 'stairs_top', 'Stairs up')
M.spawn('stairs_top', X + 20.7, 20.5, 'down')
# wide openings between downstairs rooms (no doors)
M.opening(X + 4, 14, 8, 1)              # kitchen <-> dining
M.opening(X + 15, 3, 1, 3)              # kitchen <-> back entry
M.opening(X + 15, 9, 1, 4)              # kitchen <-> hallway
M.opening(X + 15, 16, 1, 4)             # dining  <-> hallway
M.opening(X + 15, 23, 1, 3)             # dining  <-> front entry
M.opening(X + 19, 3, 1, 4)              # back entry/hall <-> living room
M.opening(X + 27, 21, 7, 1)             # living  <-> front entry
# the only interior door: the downstairs bathroom, off the hallway
M.door(X + 19, 12, horizontal=False)
# basement door under the main stairs, off the hallway
M.set(X + 19, 18, 'D')
M.obj('Basement door', X + 19, 18, 1, 1, solid=False, kind='key')
M.warp(X + 19.4, 18, 0.6, 1, 'basement', 'stairs_bottom', 'Basement door')
M.spawn('hall_basement', X + 17.4, 18.6, 'right')
# garage side door into the kitchen
M.door(X + 0, 11, horizontal=False)
# exits to the outside
M.door(X + 17, 0)                                   # back door
M.warp(X + 17, 0, 1, 1.2, 'outside', 'back_door', 'Back door')
M.spawn('back_door', X + 17.5, 3.4, 'down')
M.set(X + 30, 27, 'D')                              # front door
M.warp(X + 30, 27.3, 1, 0.7, 'outside', 'front_door', 'Front door')
M.spawn('front_door', X + 30.5, 25.4, 'up')
M.rect(3, 27, 8, 1, 'D')                            # garage door
M.warp(3, 27.3, 8, 0.7, 'outside', 'garage_door', 'Garage door')
M.spawn('garage_door', 6.4, 24.5, 'up')
# windows
M.window(X + 5, 0, 3); M.window(X + 27, 0, 3); M.window(X + 32, 0, 2)
M.side_window(X + 0, 4, 3)                                   # kitchen side window (above the garage)
M.window(X + 4, 27, 5, thin=True); M.window(X + 21, 27, 2, thin=True)
M.window(X + 33, 27, 2, thin=True)
M.side_window(X + 36, 4, 3); M.side_window(X + 36, 12, 3)
M.window(4, 8, 2)                                            # small garage window
# kitchen
M.obj('Counters + stove', X + 1, 3, 10, 1, kind='furniture')
M.obj('Fridge', X + 11, 3, 2, 1, kind='furniture')
M.obj('Pantry', X + 1, 6, 2, 3, kind='closet')
M.obj('Phone + answering machine', X + 12, 9, 2, 1, kind='key')
M.obj('Kitchen table', X + 6, 8, 4, 3, kind='furniture')
M.obj('Dining table', X + 4, 19, 7, 4, kind='furniture')
# living room
M.obj('TV + DVD cabinet', X + 22, 3, 6, 1, kind='key')
M.obj('Stereo', X + 29, 3, 3, 1, kind='key')
M.obj('Couch', X + 28, 11, 6, 2, kind='furniture')
M.obj('Armchair', X + 21, 7, 2, 2, kind='furniture')
# bathroom
M.obj('Sink', X + 21, 12, 2, 1, kind='furniture')
M.obj('Toilet', X + 24, 12, 1, 1, kind='furniture')
# front entry
M.obj('Coat closet', X + 34, 23, 2, 3, kind='closet')
M.obj('Shoe rack', X + 25, 25, 3, 1, kind='key')
# garage
M.obj('Car', 3, 13, 5, 8, kind='furniture')
M.obj('Second fridge', 1, 11, 2, 2, kind='key')
M.obj('Workbench + tools', 9, 11, 4, 2, kind='furniture')
M.obj('Bikes + skateboard', 9, 16, 3, 3, kind='key')
M.obj('Lawnmower', 10, 21, 2, 2, kind='key')
M.spawn('kitchen', X + 8, 12, 'down')

# ---------------------------------------------------------------- basement
B = Map('basement', 'Basement', HW, HH)
B.room('Basement', 0, 0, HW, HH, tint=7, label_at=(18.5, 13))
for x in (4, 14, 25, 31):
    B.window(x, 0, 2)
B.room('Stairs', 19, 9, 5, 10, top_wall=False, tint=6, label_at=(21.5, 17.4))
B.opening(20, 18, 3, 1)
B.rect(20, 10, 3, 4, 'S')
B.warp(20, 10, 3, 2, 'main', 'hall_basement', 'Stairs up')
B.spawn('stairs_bottom', 20.7, 16.5, 'down')
# zones (labels) and the things in them
B.labels += [
    {'text': 'Storage', 'x': 7, 'y': 7.5, 'kind': 'zone'},
    {'text': 'Laundry', 'x': 30, 'y': 7.5, 'kind': 'zone'},
    {'text': 'Utilities', 'x': 6, 'y': 21, 'kind': 'zone'},
    {'text': 'Workout area', 'x': 30, 'y': 21, 'kind': 'zone'},
]
B.obj('Boxes', 1, 3, 6, 2, kind='furniture')
B.obj('Christmas tree box', 8, 3, 3, 2, kind='key')
B.obj('Old stuff', 1, 9, 3, 3, kind='furniture')
B.obj('Washer', 34, 3, 2, 2, kind='key')
B.obj('Dryer', 34, 6, 2, 2, kind='key')
B.obj('Utility sink', 34, 9, 2, 2, kind='furniture')
B.obj('Folding table', 28, 3, 4, 2, kind='furniture')
B.obj('Water heater', 1, 23, 2, 3, kind='furniture')
B.obj('Furnace', 4, 23, 3, 3, kind='furniture')
B.obj('Elliptical', 33, 22, 3, 4, kind='furniture')
B.obj('Bench press', 27, 23, 4, 2, kind='furniture')
B.obj('Dumbbells', 30, 18, 3, 1, kind='furniture')

# ---------------------------------------------------------------- outside
O = Map('outside', 'Outside', 57, 56, fill='g')
LOT_L, LOT_R = 0, 56
HX, HY = 1 + G, 17           # house top-left on this map (garage sits to its left)
GY = HY + 8                  # garage top
# fences
O.rect(LOT_L, 0, LOT_R - LOT_L + 1, 1, 'F')
O.rect(LOT_L, 0, 1, 46, 'F')
O.rect(LOT_R, 0, 1, 46, 'F')
O.labels.append({'text': 'Neighbor’s fence', 'x': 53.2, 'y': 8, 'kind': 'zone'})
O.rect(51, 32, 5, 1, 'F'); O.set(53, 32, 'p')       # side gate
O.labels.append({'text': 'gate', 'x': 53.5, 'y': 31.3, 'kind': 'note'})
# house + garage footprints (solid). Bottom two rows are the street-facing facade.
O.rect(HX, HY, HW, HH, 'H')
O.rect(1, GY, G + 1, 20, 'H')
O.rect(HX, HY + HH - 2, HW, 2, '=')
O.rect(1, GY + 18, G + 1, 2, '=')
O.labels.append({'text': 'House', 'x': HX + 18.5, 'y': HY + 13, 'kind': 'room'})
O.labels.append({'text': 'Garage', 'x': 7.5, 'y': GY + 9, 'kind': 'room'})
# back door + patio
O.set(HX + 17, HY, 'D')
O.warp(HX + 17, HY, 1, 0.8, 'main', 'back_door', 'Back door')
O.spawn('back_door', HX + 17.5, HY - 2.4, 'up')
O.rect(HX + 12, HY - 6, 11, 6, 'p')
O.labels.append({'text': 'Patio', 'x': HX + 17.5, 'y': HY - 5, 'kind': 'zone'})
O.obj('Grill', HX + 13, HY - 5, 2, 2, kind='key')
O.obj('Outdoor table', HX + 18, HY - 4, 4, 3, kind='furniture')
# gardens along the back of the house
O.obj('Garden', HX + 1, HY - 3, 10, 3, solid=False, kind='garden')
O.obj('Garden', HX + 24, HY - 3, 12, 3, solid=False, kind='garden')
# backyard things
O.obj('Shed', 3, 2, 6, 5, kind='key')
O.obj('Swing set', 42, 3, 8, 4, kind='key')
O.labels.append({'text': 'Backyard (grass)', 'x': 28, 'y': 7, 'kind': 'zone'})
O.labels.append({'text': 'Yard behind garage', 'x': 7.5, 'y': 21, 'kind': 'zone'})
# right side yard: trash cans
O.obj('Trash cans', 52, 36, 3, 2, kind='key')
# front: windows on the facade, door, stoop, walk, driveway, mailbox, sidewalk, street
FY = HY + HH                 # first row in front of the house
O.set(HX + 30, FY - 1, 'D')
O.warp(HX + 30, FY - 1, 1, 0.9, 'main', 'front_door', 'Front door')
O.spawn('front_door', HX + 30.5, FY + 1.4, 'down')
O.rect(HX + 28, FY, 5, 2, 'p')
O.labels.append({'text': 'Stoop', 'x': HX + 35, 'y': FY + 0.6, 'kind': 'note'})
O.rect(HX + 30, FY + 2, 1, 4, 'p')
O.rect(2, FY - 2, 10, 2, 'D')                       # garage door
O.warp(2, FY - 1.2, 10, 0.9, 'main', 'garage_door', 'Garage door')
O.spawn('garage_door', 6.4, FY + 1.5, 'down')
O.rect(1, FY, 13, 6, 'p')
O.labels.append({'text': 'Driveway', 'x': 7.5, 'y': FY + 3, 'kind': 'zone'})
O.obj('Mailbox', HX + 32, FY + 4, 1, 1, kind='key')
O.labels.append({'text': 'Front yard', 'x': HX + 14, 'y': FY + 3, 'kind': 'zone'})
O.rect(0, FY + 6, 57, 2, 'p')
O.labels.append({'text': 'Sidewalk', 'x': 28, 'y': FY + 7, 'kind': 'zone'})
O.rect(0, FY + 8, 57, 3, 'r')
O.labels.append({'text': 'Street (later)', 'x': 28, 'y': FY + 9.6, 'kind': 'zone'})
O.rect(0, FY + 10, 57, 1, 'F')                      # edge of the playable area for now
for x in (HX + 4, HX + 21, HX + 33):
    O.rect(x, FY - 2, 2, 1, 'w')

if __name__ == '__main__':
    for m in (up, M, B, O):
        m.save()
