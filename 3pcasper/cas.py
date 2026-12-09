#!/bin/python3
# from glob import translate
import math
import json
import csv
from itertools import product, zip_longest
from copy import deepcopy
from pprint import pp
from argparse import ArgumentParser
import logging
from pathlib import Path

logging.basicConfig(filename="d.log")

import yaml

from lib import wc, densties

## constants
# TODO:use libpath
lib_path = "lib/"
pipes_data_file = lib_path + "pipes.json"
pipes_data_file2 = lib_path + "pipes.csv"
flanges_data_file = lib_path + "f150.csv"
draw_tcl_file = "draw.tcl"  # -> display.g instead of!
pipes = {}
pipes2 = {}
flanges = []

# yaml sample
ys = {}
draws = []
nozzles = []


def main():
    # an = isotrig_base_angle(200, 158.8305)
    # print(an)
    # p1 = angular_distribute(5000, 4)
    # p2 = angular_distribute(5000, 4, 45)
    # print(p1)
    # print(p2)
    # asme pipes and flanges
    load_data()
    parser = ArgumentParser()
    parser.add_argument("command")
    parser.add_argument("file")
    parser.add_argument("sfile", nargs="?")
    args = parser.parse_args()
    data_dict = {}
    if args.file:
        with open(args.file) as f:
            data_dict = yaml.safe_load(f)
    if args.sfile:
        with open(args.sfile) as f:
            sdata_dict = yaml.safe_load(f)
    match args.command:
        case "skell":
            Skell(data_dict).insert()
            exit()
        case "pv":
            pv = PressureVessel(**data_dict)
            skell = Skell(sdata_dict)
            seqs = skell.get_sequences()
            name = Path(args.file).stem
            pv.name = name
            logging.critical(name)
            path = pv.insert()
            plocation = []
            for index, coorloc in enumerate(pv.location):
                if isinstance(coorloc, (float, int)):
                    plocation.append(coorloc)
                    continue
                node, offset = coorloc.split("@")
                node = int(node.strip())
                node_loc = seqs[index][node]
                offset = offset.strip()
                if offset.endswith("%"):
                    percent = float(offset.strip("%"))
                    ratio = percent / 100
                    distance = seqs[index][node + 1] - seqs[index][node]
                    plocation.append(node_loc + distance * ratio)
                    continue
                offset = float(offset.strip())
                plocation.append(node_loc + offset)
            path_obj = Path(path)
            blast(path_obj.parts[0])
            oed("/", path)
            translate(plocation)
            accept()
            annot(name, plocation, name)
            print("set glob_compat_mode 0")
            get_rccs_data(nozzles, "var/equips/" + name + ".flngs.yaml")
            # get_rccs_data(nozzles, "var/equips/" + path_obj.parts[0] + ".flngs.yaml")
            exit()
    ###Skell
    print("making skell")
    global ys
    ys = yaml.safe_load(yaml_sample)
    sample = ys
    s = Skell(sample)
    s.insert()
    # print(s.get_sequences())
    # print(blue)
    # print(color('blue'))
    # rcc = RCC('test',[0,0,0], [0,0,3000],1000)
    # trcc = Shell(rcc,20)
    # trcc.insert()
    # tsh=ToriSphEnd('d',3000,15)
    # tsh.insert()
    """
    pvn = yaml.safe_load(pv_sample)
    # pp(pv)
    pv = PressureVessel(
        "n", 2000, 3000, 15, nozzles=pvn["nozzles"], support=pvn["supports"]
    )
    pv2 = PressureVessel(
        "n2", 2000, 3000, 15, nozzles=pvn["nozzles"], support=pvn["supports"]
    )
    inserted_pv = pv.insert()
    inserted_pv2 = pv2.insert()
    print(f"B {inserted_pv2}")
    print(f"oed / {inserted_pv2}")
    translate([7000, 0, 0])
    accept()
    """
    # draws = []
    # draws.append(inserted_pv,ins)
    # with open(draw_tcl_file, "w") as f:
    #    for i in draws:
    #        print("e", i, file=f)
    # print("mater -d EXAMPLE_DENSITIES")
    # pp(pipes)
    # pp(flanges)
    # p=Pipe('ddd', 300, 30)
    # p.insert()
    # f=Flange('z',500,300,50)
    # f.insert()
    # q = Pipe.dn("rrr", 100)
    # qq = Pipe.dn("RRR", 300)
    # q.insert()
    # qq.insert()
    # f = Flange.dn("ff", 500)
    # f.insert()
    # v=lkv(pipes2,'DN',str(100))
    # vv=lkv(flanges,'MM',str(100))
    # pp(v)
    # pp(vv)
    # nz = Nozzle("z", 200)
    # nz.insert()
    ###c = IBeam("c", 1000, 100, 20, 10, 50, shape="i")
    ###c.insert()
    ###get_rccs_data(nozzles)


def annot(obj_name, vert, label, offset=None, hor=1, ver=1, size=5, angle=0):
    """Python is Beauty that killed the Beast!"""
    if offset == None:
        offset = [0, 0]
    offset = " ".join(map(str, offset))
    vert = " ".join(map(str, vert))
    print(f"in {obj_name}.a annot {vert} {label} {offset} {hor} {ver} {size} {angle}")


def isotrig_base_angle(arm, base):
    base_angel_rad = math.acos(base / 2 / arm)
    base_angel_deg = math.degrees(base_angel_rad)
    return base_angel_deg


def get_rccs_data(rcc_list, file_name="rccs_data.yaml"):
    ascript_p = f"""
    set glob_compat_mode 0
    set con_file [open {file_name} w]
    """
    print(ascript_p)
    for i in rcc_list:
        ascript_p = f"""
        puts $con_file "{i}:";
        puts $con_file "  H: \\[ [join [db get {i} H] ", "] \\]";
        puts $con_file "  V: \\[ [join [db get {i} V] ", "] \\]"
        """
        ascript_p = f"""
        puts $con_file "{i}:"
        set h [get {i} H]
        set v [get {i} V]
        set jh [join $h ", "]
        set jv [join $v ", "]
        puts $con_file "  H: \\\[ $jh \\\]"
        puts $con_file "  V:  \\\[ $jv \\\]"
        """
        print(ascript_p)
    ascript_p = f"""
    flush $con_file
    close $con_file
    """
    print(ascript_p)


def lkv(list, key, val):
    """look list of dicts for key and val contained elements"""
    return [i for i in list if i[key] == val][0]


def load_data():
    global pipes, pipes2, flanges
    with open(pipes_data_file) as f:
        pipes = json.load(f)["pipes"]
    with open(flanges_data_file) as f:
        flanges = list(csv.DictReader(f))
    with open(pipes_data_file2) as f:
        pipes2 = list(csv.DictReader(f))


def color(name, sep=" "):
    """take color string and return corosponding
    rgb components separated by sep
    """
    return sep.join([str(i) for i in list(wc.name_to_rgb(name))])


def mater_plastic(color, transparency=0.0, reflection=0.0):
    """construct mater command arguments supplied after group.
    mater group "shader" color inherent?
    """
    color_string = " ".join(map(str, color))
    return f'"plastic {{tr {transparency} re {reflection}}}" {color_string} 0'


def pmater(name, clr="grey", tr=0.0, re=0.0):
    """take object and return command
    to set its mater to plastic with
    - color clr
    - tranparency tr
    - reflection re
    """
    # color_code = color(clr)
    s = f'mater  {name} "plastic {{ tr {tr} re {re} }}" {clr} 0'
    print(s)
    # mater region1 "plastic {tr 0.5 re 0.2}" 210 100 100 0


def orot(angles):
    angles_string = " ".join(map(str, angles))
    print(f"orot {angles_string}")


def translate(point):
    point_string = " ".join(map(str, point))
    print(f"translate {point_string}")


def get_vector(from_point, to_point):
    """convert from and to points to point and vector"""
    return [
        to_c - fro_c
        for to_c, fro_c in zip_longest(
            to_point,
            from_point,
            fillvalue=0,
        )
    ]


##Skell data yaml sample
yaml_sample = """ #yaml: 
name: ea
location: [0,0,0]
rotation: [0,0,0]

collumns:
  count: 5
  absolutes:
    0: 0
    1: 3000
  offsets:
    default: 2500
    2: 3500

rows:
  count: 7
  absolutes:
    0: 0
    1: 3000
  offsets:
    default: 2500
    2: 3500

plans:
  count: 4
  absolutes:
    0: 0
    1: 4000
  offsets:
    default: 2500
    2: 3500

long_beam:
  total_height: 150
  flange_width: 100
  web_thick: 20
  flange_thick: 10
  rotation: [0,0,0]
  handle: tos
  type: fi

cross_beam:
  total_height: 150
  flange_width: 100
  web_thick: 20
  flange_thick: 10
  rotation: [0, 0, -90]
  handle: tos
  type: fi

post:
  total_height: 150
  flange_width: 100
  flange_thick: 10
  web_thick: 20
  handle: cen
  rotation: [0, 90, 0]
  type: fi

beams:
  0_1_1_v:
    total_height: 150
    flange_width: 100
    web_thick: 20
    flange_thick: 10
    rotation: [0, 90, 0]
    type: fi

margin: 5000
floor_depth: 2000
"""

# PV
pv_sample = """#yaml
name: test
location: [0,0,0] #or cen of 0-1, 
rotation: [0,0,0]
diameter: 2000
length: 2500
thick: -12
end1_thick: -12
end2_thick: -12
supports:
    type: cchannel
    height: 1000
    number: 4
    start_at: 45
    web_height: 100
    web_thick: 10
    flange_width: 50
    flange_thick: 7
    plate_offset: 100
    plate_thick: 10
    foundation_offset: 20
    foundation_height: 200
nozzles:
    discharge: {grp: lower, dn: 100,x: 0 ,y: 0 }
    drain1: {grp: lower, dn: 50,r: 500  ,theta: 0 }
    d500: {grp: section, dn: 500,h: 500  ,theta: 125 }
    discharge2: {grp: upper, dn: 100,x: 0 ,y: 0 }
    drain3: {grp: upper, dn: 50,r: 500  ,theta: 0 }
"""


def angular_distribute(diameter, number, start_angle=0):
    distributed_points = []
    step_angle = 360 / number
    for step in range(number):
        angle = step * step_angle + start_angle
        rad = math.radians(angle)
        x = diameter / 2 * math.cos(rad)
        y = diameter / 2 * math.sin(rad)
        data = {"angle": angle, "x": x, "y": y}
        distributed_points.append(data)
    return distributed_points


##Skell json data sample
sample = {
    "name": "ea",
    "location": [0, 0, 0],
    "rotation": [0, 0, 0],
    "collumns": {
        "absolutes": {0: 0, 1: 3000},
        "count": 5,
        "offsets": {"default": 2500, 2: 3500},
    },
    "rows": {
        "absolutes": {0: 0, 1: 3000},
        "count": 7,
        "offsets": {"default": 2500, 2: 3500},
    },
    "plans": {
        "absolutes": {0: 0, 1: 4000},
        "count": 4,
        "offsets": {"default": 2500, 2: 3500},
    },
    "long_beam": {
        "flange_thick": 10,
        "flange_width": 100,
        "handle": "tos",
        "rotation": [0, 0, 0],
        "total_height": 150,
        "type": "fi",
        "web_thick": 20,
    },
    "cross_beam": {
        "flange_thick": 10,
        "flange_width": 100,
        "handle": "tos",
        "rotation": [0, 0, -90],
        "total_height": 150,
        "type": "fi",
        "web_thick": 20,
    },
    "post": {
        "flange_thick": 10,
        "flange_width": 100,
        "handle": "cen",
        "rotation": [0, 90, 0],
        "total_height": 150,
        "type": "fi",
        "web_thick": 20,
    },
    "beams": {
        "0_1_1_v": {
            "flange_thick": 10,
            "flange_width": 100,
            "rotation": [0, 90, 0],
            "total_height": 150,
            "type": "fi",
            "web_thick": 20,
        },
    },
    "margin": 5000,
    "floor_depth": 2000,
}


# TODO: fix deafault dict arguments
class SequenceDescriptor:
    """python range like but allowing excptions"""

    def __init__(self, count=3, absolutes={0: 0}, offsets={"default": 3000}):
        # print(count)
        self.count = count
        self.absolutes = absolutes
        self.offsets = offsets

    def get_squence(self):
        sequence = [0] * self.count
        for i in range(self.count):
            # always take zero from absolutes
            if i in self.absolutes:
                sequence[i] = self.absolutes[i]
                continue
            elif i in self.offsets:
                sequence[i] = sequence[i - 1] + self.offsets[i]
            else:
                sequence[i] = sequence[i - 1] + self.offsets["default"]
        return sequence


class Sph:
    def __init__(self, name, vertex, radius):
        self.name = name
        self.vertex = vertex
        self.radius = radius

    def insert(self, prefix="", suffix=".s"):
        long_name = prefix + self.name + suffix
        vertex_string = " ".join(map(str, self.vertex))
        print(f"in {long_name} sph {vertex_string} {self.radius}")
        return long_name


class RPP:
    def __init__(self, name, xmin, xmax, ymin, ymax, zmin, zmax):
        self.name = name
        self.xmin = xmin
        self.xmax = xmax
        self.ymin = ymin
        self.ymax = ymax
        self.zmin = zmin
        self.zmax = zmax

    def insert(self, prefix="", suffix=".s"):
        long_name = prefix + self.name + suffix
        s = self
        print(f"in {long_name} rpp {s.xmin} {s.xmax}  {s.ymin} {s.ymax} \
                {s.zmin} {s.zmax}")
        return long_name


class Tor:
    def __init__(self, name, vertex, normal, radius_big, radius):
        self.name = name
        self.vertex = vertex
        self.normal = normal
        self.radius_big = radius_big
        self.radius = radius

    def insert(self, prefix="", suffix=".s"):
        long_name = prefix + self.name + suffix
        vertex_string = " ".join(map(str, self.vertex))
        normal_string = " ".join(map(str, self.normal))
        print(f"in {long_name} tor {vertex_string} \
                {normal_string} {self.radius_big} {self.radius}")
        return long_name


class RCC:
    def __init__(self, name, vertex, vector, radius):
        self.name = name
        self.vertex = vertex
        self.vector = vector
        self.radius = radius

    @classmethod
    def fromto(cls, name, from_p, to_p, radius):
        vector = get_vector(from_p, to_p)
        vertex = from_p
        return cls(name, vertex, vector, radius)

    def insert(self, prefix="", suffix=".s"):
        long_name = prefix + self.name + suffix
        vertex_string = " ".join(map(str, self.vertex))
        vector_string = " ".join(map(str, self.vector))
        print(f"in {long_name} rcc {vertex_string} " f"{vector_string} {self.radius}")
        return long_name


class TRC:
    def __init__(self, name, vertex, vector, radius, radius_top):
        self.name = name
        self.vertex = vertex
        self.vector = vector
        self.radius = radius
        self.radius_top = radius_top

    @classmethod
    def fromto(cls, name, from_p, to_p, radius, radius_top):
        vector = get_vector(from_p, to_p)
        vertex = from_p
        return cls(name, vertex, vector, radius, radius_top)

    def insert(self, prefix="", suffix=".s"):
        long_name = prefix + self.name + suffix
        vertex_string = " ".join(map(str, self.vertex))
        vector_string = " ".join(map(str, self.vector))
        print(
            f"in {long_name} trc {vertex_string} "
            f"{vector_string} {self.radius} {self.radius_top}"
        )
        return long_name


class Shell:
    def __init__(self, rcc, thick, ref=0):
        self.name = rcc.name
        self.thick = thick
        self.ref = 0
        self.inner_rcc = deepcopy(rcc)
        self.inner_rcc.name += "-inner"
        self.outer_rcc = deepcopy(rcc)
        self.outer_rcc.name += "-outer"
        if type(self) == TRC:
            self.trc = True
        else:
            self.trc = False
        if ref == 0:
            self.outer_rcc.radius += thick
            if self.trc:
                self.outer_rcc.radius_base += thick
        elif ref == 1:
            self.inner_rcc.radius -= thick / 2
            self.outer_rcc.radius += thick / 2
            if self.trc:
                self.inner_rcc.radius_base -= thick / 2
                self.outer_rcc.radius_base += thick / 2
        elif ref == 2:
            self.inner_rcc.radius -= thick
            if self.trc:
                self.outer_rcc.radius_base -= thick

    def insert(self, prefix="", suffix="-sh.c"):
        long_name = prefix + self.name + suffix
        inner_name = self.inner_rcc.insert()
        outer_name = self.outer_rcc.insert()
        print(f"comb {long_name} u {outer_name} - {inner_name}")
        return {"name": long_name, "outer": outer_name, "inner": inner_name}


class ToriSphEnd:
    def __init__(self, name, diameter, thick, ref=0):
        self.name = name
        self.diameter = diameter
        self.thick = thick
        self.ref = ref
        self.barrel_height = 3.5 * thick
        self.sph_z = 0

    def insert(self, prefix="", suffix="-tse.c"):
        long_name = prefix + self.name + suffix
        long_name_filled = prefix + self.name + "-filled" + suffix
        group_name = long_name[:-2] + ".g"
        tori_radius = self.diameter / 10
        # h J
        # torus ring center height
        tori_height = (
            (self.diameter - tori_radius) ** 2 - (self.diameter / 2 - tori_radius) ** 2
        ) ** 0.5
        tori_ring_radius = self.diameter / 2 - tori_radius
        sph_z = -self.diameter + self.barrel_height + (self.diameter - tori_height)
        self.sph_z = abs(sph_z)

        barrel = RCC(
            self.name + "-barrel",
            [0, 0, 0],
            [0, 0, self.barrel_height],
            self.diameter / 2,
        )
        shell_barrel = Shell(barrel, self.thick, self.ref)

        torus = Tor(
            self.name + "-tor",
            [0, 0, self.barrel_height],
            [0, 0, 1],
            tori_ring_radius,
            tori_radius,
        )
        shell_torus = Shell(torus, self.thick, self.ref)

        spher = Sph(self.name + "-sph", [0, 0, sph_z], self.diameter)
        shell_sph = Shell(spher, self.thick, self.ref)

        barrel_inserted = shell_barrel.insert()
        torus_inserted = shell_torus.insert()
        sph_inserted = shell_sph.insert()
        cutter = RCC(
            self.name + "-cutter",
            [0, 0, self.barrel_height],
            [0, 0, -self.diameter - 1],
            self.diameter / 2 + self.thick + 1,
        )
        # cutter = RCC(self.name+'-cutter', [0,0,self.barrel_height],[0,0,-self.barrel_height-tori_radius-1] ,self.diameter/2 + self.thick+1)
        con_cutter = TRC(
            self.name + "-cutter2",
            [0, 0, self.diameter + self.thick + sph_z + 1],
            [0, 0, -self.diameter - 1],
            tori_ring_radius * (self.diameter + 1) / tori_height,
            0.01,
        )
        cutter_inserted = cutter.insert()
        con_cutter_inserted = con_cutter.insert()
        # TODO:un hard coded strings
        print(
            f"comb {self.name}-knuckil.c"
            f" u {torus_inserted['name']}"
            f" - {con_cutter_inserted}"
            f" - {cutter_inserted}"
        )
        print(
            f"comb {self.name}-dish.c"
            f" u {sph_inserted['name']}"
            f" + {con_cutter_inserted}"
        )
        print(
            f"comb {long_name}"
            f" u  {self.name}-knuckil.c"
            f" u {self.name}-dish.c"
            f" u {barrel_inserted['name']}"
        )

        print(
            f"comb {long_name_filled}"
            f" u  {sph_inserted['inner']}"
            f" + {con_cutter_inserted}"
            f" - {cutter_inserted}"
            f" u  {torus_inserted['inner']}"
            f" - {con_cutter_inserted}"
            f" - {cutter_inserted}"
            f" u {barrel_inserted['inner']}"
        )
        # pmater(long_name_filled, "cyan", 0.0, 0.0)
        print(f"g {group_name} {long_name} {long_name_filled}")
        return {
            "group": group_name,
            "name": long_name,
            "filled": long_name_filled,
            "barrel": barrel_inserted,
            "torus": torus_inserted,
            "sph": sph_inserted,
        }
        # inserting supports


# TODO: implement outer od and inner thickness
class PressureVessel:
    def __init__(
        self,
        name,
        diameter,
        length,
        shell_thick,
        ends_thick=0,
        nozzles=None,
        support=None,
        location=None,
        rotation=None,
    ):
        self.name = name
        self.diameter = diameter
        self.length = length
        self.nozzles = nozzles
        self.support = support
        self.location = location
        self.rotation = rotation
        self.shell_thick = shell_thick
        self.ends_thick = shell_thick if ends_thick == 0 else ends_thick
        self.sph_z = 0

    def insert(self, prefix="", suffix="-pv.c"):
        """uncut punch trim fill sec.g"""
        uncut_name = self.name + "-uncut.c"
        punch_name = self.name + "-punch.c"
        trim_name = self.name + "-trim.c"
        long_name = prefix + self.name + suffix
        fill_name = long_name[:-2] + "-fill.c"
        group_name = long_name[:-2] + ".g"
        fill_region_name = long_name[:-2] + "-fill.r"
        lower_end_name = "-lowerend"
        section_name = "-section"
        upper_end_name = "-upperend"
        supports_name = self.name + "-supports.c"
        supports_region_name = supports_name[:-2] + ".r"
        foundations_name = self.name + "-foundations.c"
        foundations_region_name = foundations_name[:-2] + ".r"
        placing_name = self.name + "-placing.c"
        display_name = self.name + "-display.g"
        region_name = long_name[:-2] + ".r"

        lower_end = ToriSphEnd(
            self.name + lower_end_name,
            self.diameter,
            self.ends_thick,
        )

        # TODO:rename print vars to ..._p
        section = RCC(
            self.name + section_name,
            [0, 0, 0],
            [0, 0, self.length],
            self.diameter / 2,
        )
        section_shell = Shell(section, self.shell_thick)
        upper_end = ToriSphEnd(
            self.name + upper_end_name,
            self.diameter,
            self.ends_thick,
        )
        lower_end_inserted = lower_end.insert()
        section_inserted = section_shell.insert()
        upper_end_inserted = upper_end.insert()
        self.sph_z = lower_end.sph_z

        ## group key contains both steel
        #  end and water fill portion.
        ##  decide: using textwrap.dedent will imped new lines into
        #   string

        ## raising upper end group from ground.
        blast(upper_end_inserted["group"])
        upper_end_path = (
            f"{upper_end_inserted['group']}/"
            f"{upper_end_inserted['name']}/"
            f"{upper_end_inserted['barrel']['name']}/"
            f"{upper_end_inserted['barrel']['inner']}"
        )
        oed("/", upper_end_path)
        print(f"translate 0 0 {self.length}")
        accept()

        ## flipping lower end on the ground ie. from dome to
        #  arabic(tasa) :)
        blast(lower_end_inserted["group"])
        lower_end_path = (
            f"{lower_end_inserted['group']}/"
            f"{lower_end_inserted['name']}/"
            f"{lower_end_inserted['barrel']['name']}/"
            f"{lower_end_inserted['barrel']['inner']}"
        )
        oed("/", lower_end_path)
        print(f"orot 180 0 0")
        accept()

        # whole shell before cutting nozzles holes
        uncut_comb_p = (
            f"comb  {uncut_name}"
            f" u {lower_end_inserted['group']}/{lower_end_inserted['name']} "
            f" u {section_inserted['name']}"
            f" u {upper_end_inserted['group']}/{upper_end_inserted['name']}"
        )
        print(uncut_comb_p)

        # TODO: consider test replacing push command with copymat
        copymat_upper_p = (
            f"copymat {upper_end_inserted['group']}/{upper_end_inserted['name']}"
            f" {uncut_name}/{upper_end_inserted['name']}"
        )
        print(copymat_upper_p)

        copymat_lower_p = (
            f"copymat {lower_end_inserted['group']}/{lower_end_inserted['name']}"
            f" {uncut_name}/{lower_end_inserted['name']}"
        )
        print(copymat_lower_p)

        # whole filling water
        fill_comb_p = (
            f"comb  {fill_name}"
            f" u {lower_end_inserted['group']}/{lower_end_inserted['filled']}"
            f" u {section_inserted['inner']}"
            f" u {upper_end_inserted['group']}/{upper_end_inserted['filled']}"
        )
        print(fill_comb_p)

        print(
            f"copymat {upper_end_inserted['group']}/{upper_end_inserted['filled']} "
            f"{fill_name}/{upper_end_inserted['filled']}"
        )
        print(
            f"copymat {lower_end_inserted['group']}/{lower_end_inserted['filled']} "
            f"{fill_name}/{lower_end_inserted['filled']}"
        )
        print(f"kill {upper_end_inserted['group']} {lower_end_inserted['group']}")
        print(f"r {fill_region_name} u {fill_name}")
        print(f"remat {fill_region_name} {densties.Water_Liquid}")
        pmater(fill_region_name, color("cyan"), tr=0.5)

        ## creating nozzles
        # TODO: implementing radial end nozzles
        for nzl_name, nzl_data in self.nozzles.items():
            nzl_name = self.name + "-" + nzl_name
            group = nzl_data["grp"]
            nzl_length = 200
            # CHECK: **0.50 should moved to outer parentheisis :CHECKD 7
            nzl_sub = (
                self.diameter / 2
                - ((self.diameter / 2) ** 2 - (nzl_data["dn"] / 2) ** 2) ** 0.50
            )
            match group:
                case "lower" | "upper":
                    nzl_length += self.diameter - self.sph_z
                case "section":
                    nzl_length += nzl_sub

            # TODO: add thicknesses and turn dn into od
            nzl = Nozzle(nzl_name, nzl_data["dn"], length=nzl_length)
            nzl_inserted = nzl.insert()
            nzl_trimmrd = nzl_name + "-trimmed.c"
            blast(nzl_inserted["name"])
            # pmater(nzl_inserted["name"], "green")
            oed_path = (
                f"{nzl_inserted['name']}/"
                f"{nzl_inserted['pipe']['name']}/"
                f"{nzl_inserted['pipe']['inner']}"
            )
            oed("/", oed_path)
            x, y, z = 0, 0, 0
            match group:
                case "upper" | "lower":
                    if {"x", "y"}.issubset(nzl_data):
                        x, y = nzl_data["x"], nzl_data["y"]
                    if {"r", "theta"}.issubset(nzl_data):
                        r, theta = nzl_data["r"], nzl_data["theta"]
                        theta_rad = math.radians(theta)
                        x = r * math.cos(theta_rad)
                        y = r * math.sin(theta_rad)
            match group:
                case "lower":
                    orot([0, 90, 0])
                case "upper":
                    z = self.length
                    orot([0, -90, 0])
            match group:
                case "upper" | "lower":
                    translate([x, y, z])
            match group:
                case "section":
                    z = nzl_data["h"]
                    x = self.diameter / 2 - nzl_sub - 50
                    translate([x, y, z])
                    accept()
                    oed("/", oed_path)
                    print("keypoint 0 0 0")
                    orot([0, 0, nzl_data["theta"]])
            accept()

            # TODO: undict all formated strings

            comb_p = (
                f"comb {punch_name}"
                f" u {nzl_inserted['name']}/"
                f"{nzl_inserted['pipe']['name']}/"
                f"{nzl_inserted['pipe']['outer']}"
            )
            print(comb_p)

            copy_mat_p = (
                f"copymat {nzl_inserted['name']}/"
                f"{nzl_inserted['pipe']['name']} "
                f"{punch_name}/{nzl_inserted['pipe']['outer']}"
            )
            print(copy_mat_p)

            # cutting nozzle pipe by filling woter body
            print(f"c {nzl_trimmrd} {nzl_inserted['name']} - {fill_name}")

            # adding trimmed nozzle to group of nozzles
            print(f"comb {trim_name} u {nzl_trimmrd}")

            # collecting connection end data
            desk_path = (
                f"{group_name}/"
                f"{display_name}/"
                f"{region_name}/"
                f"{long_name}/"
                f"{trim_name}/"
                f"{nzl_trimmrd}/"
                f"{nzl_inserted['name']}/"
                f"{nzl_inserted['flange']['name']}/"
                f"{nzl_inserted['flange']['desk']}"
            )
            nozzles.append(desk_path)

        # final eq combination uncut_body - punch_holes u trim_name(trimmed nozzles group)
        print(f"c {long_name} {uncut_name} - {punch_name} u {trim_name}")
        ### region_name = long_name[:-2] + ".r"

        ## Supports:
        # print(self.support)
        supports_number = self.support["number"]
        supports_start_angle = self.support["start_at"]
        # TODO: Handle thickness in below linw
        supports_points = angular_distribute(
            self.diameter, supports_number, supports_start_angle
        )
        for no, point_data in enumerate(supports_points):
            print("#", no, point_data)
            support = IBeam(
                self.name + "-sup-" + str(no),
                self.support["height"],
                self.support["web_height"],
                self.support["web_thick"],
                self.support["flange_thick"],
                self.support["flange_width"],
                # [point_data["x"], point_data["y"], 0.0],
                # TODO: Handle thicl below
                [self.diameter / 2 + self.shell_thick, 0.0, 0.0],
                [0, -90, 0],
                shape="c",
            )
            support_inserted_dict = support.insert(api=1)
            inserted_name = support_inserted_dict["name"]
            orig = support_inserted_dict["orig"]
            # draws.append(inserted_name)
            blast(inserted_name)
            path = f"{inserted_name}/{orig}"
            # oed("/", path)
            # orot([0, 0, 90])
            # print(f"tra 0 -{10} 0")
            # print(f"keypoint {self.diameter/2+self.shell_thick} 0 0")
            # angle = isotrig_base_angle(
            #    self.diameter / 2 + self.shell_thick, 200 - 2 * 10
            # )
            # half_head_angle = (180 - 2 * angle) / 2
            # print( f"orot 0 0 {angle}")

            # accept()
            # oed("/", path)
            # print("keypoint 0 0 0")
            # orot([0, 0, half_head_angle])
            # accept()
            # delta = 100 - (
            delta = self.support["flange_width"] - (
                ((self.diameter / 2 + self.shell_thick) ** 2 - (90) ** 2) ** 0.5
                - (self.diameter / 2 + self.shell_thick)
            )
            oed("/", path)
            orot([0, 0, 90])
            accept()

            oed("/", path)
            print(f"tra {delta-self.shell_thick} 0 0")
            accept()

            oed("/", path)
            print("keypoint 0 0 0")
            orot([0, 0, point_data["angle"]])
            accept()
            print(f"comb {supports_name} u {inserted_name}")
            print(f"#c {supports_name} {inserted_name}")
            # Plate
            sup = self.support
            dia = (sup["web_height"] ** 2 + sup["flange_width"] ** 2) ** 0.5
            totaloff = dia / 2 + sup["plate_offset"]
            x = point_data["x"]
            y = point_data["y"]
            z = sup["height"]
            plate = RPP(
                self.name + "-plt-" + str(no),
                x - totaloff,
                x + totaloff,
                y - totaloff,
                y + totaloff,
                -z - sup["plate_thick"],
                -z,
            )
            inserted_plate = plate.insert()
            print(f"comb {supports_name} u {inserted_plate}")
            # Foundation
            found_offset = totaloff + sup["foundation_offset"]
            z = z + sup["plate_thick"]
            found = RPP(
                self.name + "-fnd-" + str(no),
                x - found_offset,
                x + found_offset,
                y - found_offset,
                y + found_offset,
                -z - sup["foundation_height"],
                -z,
            )
            inserted_found = found.insert()
            print(f"comb {foundations_name} u {inserted_found}")
        base_center_ref = Sph(
            self.name + "base-center", [0, 0, -z - sup["foundation_height"]], 50
        )
        inserted_base_cen_ref = base_center_ref.insert()
        print(f"comb {placing_name} u {inserted_base_cen_ref}")

        print(f"comb {supports_name} - {long_name}")
        print(f"r  {region_name} u {long_name}")
        print(f"remat  {region_name} {densties.Stainless_Steel_AISI_304}")
        pmater(region_name, "153 163 163", re=0.1)
        print(f"r  {supports_region_name} u {supports_name}")
        print(
            f"remat  {supports_region_name} {densties.steel_carbon_type_1020_0_2_0_6_c}"
        )
        pmater(supports_region_name, "88 94 94")
        print(f"r  {foundations_region_name} u {foundations_name}")
        print(f"remat  {foundations_region_name} {densties.Concrete_Portland}")
        pmater(foundations_region_name, "242 242 242")

        # print(
        # blast(support_inserted)
        ###display_name = self.name + "-display.g"
        print(
            f"g {display_name}  {region_name} {supports_region_name} {foundations_region_name}"
        )

        ## handling sections
        # TODO: tobe abstracted and separated
        boxes_name = self.name + "-boxes.g"
        secs_name = self.name + "-secs.g"
        bb_name = f"bb-{long_name[:-2]}.s"
        group_name = long_name[:-2] + ".g"

        print(f"bb -c {bb_name} {display_name}")
        print(f"g {boxes_name} {bb_name}")
        for index, direction in enumerate(["x", "y", "z"]):
            vector = [1.0, 1.0, 1.0]
            # sign should be renamed to sign factor
            # bb_name = f"bb-{long_name[:-2]}-{direction}.s"
            bb_name_comb = bb_name[:-2] + f"-{direction}.c"
            bb_name_comb_mir = bb_name[:-2] + "-mir" + f"-{direction}.c"

            sec_name = "sec-" + bb_name_comb
            sec_name_mir = "sec-" + bb_name_comb_mir
            # print(f"bb -c {bb_name} {long_name}")
            print(f"c {bb_name_comb} {bb_name}")
            blast(bb_name_comb)
            print(f"oed / {bb_name_comb}/{bb_name}")
            vector[index] = vector[index] * 0.5
            vector_string = " ".join(map(str, vector))
            print(f"sca {vector_string}")
            accept()
            print(f"c {bb_name_comb_mir} {bb_name} - {bb_name_comb}")
            print(f"g {boxes_name} {bb_name_comb} {bb_name_comb_mir}")
            print(
                f"c {sec_name} ( {display_name} u {fill_region_name} ) + {bb_name_comb}"
            )
            print(
                f"c {sec_name_mir} ( {display_name}  u {fill_region_name} ) + {bb_name_comb_mir}"
            )
            print(f"g {secs_name} {sec_name} {sec_name_mir}")
        print(
            f"g {group_name} {display_name} {fill_region_name} {secs_name} {boxes_name} {placing_name}"
        )
        #        return display_name
        return f"{group_name}/{placing_name}/{inserted_base_cen_ref}"


#    def getDefaultPath():
# exit()


class Pipe:
    def __init__(
        self, name, outer_diameter, thick, length=1000, rotation=None, location=None
    ):
        self.name = name
        self.outer_diameter = outer_diameter
        self.thick = thick
        self.length = length
        self.rotation = rotation or [1, 0, 0]
        self.location = location or [0, 0, 0]

    @classmethod
    def dn(cls, name, dn, length=1000, rotation=None, location=None):
        """
        NPS,DN,OD,SCH_5s,SCH_10s,SCH_10,SCH_20,SCH_30,SCH_40s,SCH_STD,SCH_40,
        SCH_60,SCH_80s,SCH_XS,SCH_80,SCH_100,SCH_120,SCH_140,SCH_160,SCH_XXS
        1/8,6,10.3,1.24,1.73,1.73,,,,1.73,2.41,2.41,,2.41,,,,,,
        1/4,8,13.7,1.65,2.24,2.24,,,,2.24,3.02,3.02,,3.02,,,,,,
        """
        record = lkv(pipes2, "DN", str(dn))
        d = float(record["OD"])
        t = float(record["SCH_STD"])
        return cls(name, d, t, length, rotation, location)

    def insert(self, prefix="", suffix="-spl.c"):
        # long_name = prefix + self.name + suffix
        vector = [i * self.length for i in self.rotation]
        rcc = RCC(self.name, self.location, vector, self.outer_diameter / 2)
        shell = Shell(rcc, self.thick, 2)
        return shell.insert(prefix=prefix, suffix=suffix)


# class FlangeDims:
#   def __init__(self,face_diameter=0 ,face_raise=0,hub_diameter=0 ,hub_height ,bore_d,hole_d,n_holes,location,rotation):
class Flange:
    def __init__(
        self,
        name,
        outer_diameter,
        inner_diameter,
        thick,
        rotation=None,
        location=None,
        dimensions=None,
    ):
        self.name = name
        self.outer_diameter = outer_diameter
        self.inner_diameter = inner_diameter
        self.thick = thick
        self.rotation = rotation or [1, 0, 0]
        self.location = location or [0, 0, 0]
        self.dimensions = dimensions

    @classmethod
    def dn(cls, name, dn, rotation=None, location=None):
        """
        mm,inch,D,B2,t,T2,X,h,n,K,G,f,kg
        15,1/2,88.9,22.35,11.18,15.75,30.23,15.75,4,60.45,35.05,1.6,0.4
        20,3/4,98.55,27.69,12.7,15.75,38.1,15.75,4,69.85,42.93,1.6,0.57
        25,1,107.95,34.54,14.22,17.53,49.28,15.75,4,79.25,50.8,1.6,0.78
        32,1 1/4,117.35,43.18,15.75,20.57,58.67,15.75,4,88.9,63.5,1.6,1.02
        """
        record = lkv(flanges, "mm", str(dn))
        return cls(
            name,
            float(record["D"]),
            float(record["B2"]),
            float(record["t"]),
            rotation,
            location,
        )

    def insert(self, prefix="", suffix="-flng.c"):
        long_name = prefix + self.name + suffix
        desk = RCC(
            self.name + "-desk",
            self.location,
            [i * self.thick for i in self.rotation],
            self.outer_diameter / 2,
        )
        hub = RCC(
            self.name + "-hub",
            self.location,
            [i * self.thick for i in self.rotation],
            self.inner_diameter / 2,
        )
        dinserted = desk.insert()
        hinserted = hub.insert()
        print(f"c {long_name}  {dinserted} - {hinserted}")
        return {"name": long_name, "desk": dinserted, "hub": hinserted}


class Nozzle:
    def __init__(self, name, dn, length=400):
        self.name = name
        self.name = name
        self.dn = dn
        self.length = length

    def insert(self, prefix="", suffix="-nzle.c"):
        long_name = prefix + self.name + suffix
        pipe = Pipe.dn(self.name, self.dn, self.length)
        flange = Flange.dn(self.name, self.dn)
        flange.location = [pipe.length + pipe.thick, 0, 0]
        flange.rotation = [-1, 0, 0]
        pipe_inserted = pipe.insert()
        flange_inserted = flange.insert()
        print(f"c {long_name}  {pipe_inserted['name']} u {flange_inserted['name']}")
        return {"name": long_name, "pipe": pipe_inserted, "flange": flange_inserted}


class IBeam:
    def __init__(
        self,
        name,
        length,
        total_height,
        web_thick,
        flange_thick,
        flange_width,
        location=[0, 0, 0],
        rotation=[0, 0, 0],
        handle="cen",
        shape="i",
        **kargs,
    ):
        """--- --- ---
        TODO: changing and raising undescriptive names
        """

        if shape == "c":
            flange_min_x = 0
            flange_max_x = flange_width
            web_min_x = 0
            web_max_x = web_thick
        elif shape == "i":
            flange_min_x = -flange_width / 2
            flange_max_x = flange_width / 2
            web_min_x = -web_thick / 2
            web_max_x = web_thick / 2
        self.lower_flange = RPP(
            name + "-lflng",
            0,
            length,
            flange_min_x,
            flange_max_x,
            0,
            flange_thick,
        )
        self.web = RPP(
            name + "-web",
            0,
            length,
            web_min_x,
            web_max_x,
            flange_thick,
            total_height - flange_thick,
        )
        self.upper_flange = RPP(
            name + "-uflng",
            0,
            length,
            flange_min_x,
            flange_max_x,
            total_height - flange_thick,
            total_height,
        )
        self.orig = Sph(name + "-o", [0, 0, total_height / 2], web_thick / 2)
        self.tos = Sph(name + "-t", [0, 0, total_height], web_thick / 2)
        self.handle = handle
        self.rotation = rotation
        self.location = location
        self.name = name
        self.solids = [self.lower_flange, self.web, self.upper_flange]
        self.solids_labels = ["lower_flange", "web", "upper_flange"]
        self.guides = [self.orig, self.tos]
        self.guide_labelss = ["orig", "tos"]

    def insert(self, prefix="", suffix=".c", api=0):
        long_name = prefix + self.name + suffix
        unions = [i.insert() for i in self.solids]
        unions_dict = {k: i for k, i in zip(self.solids_labels, unions)}
        unions_u_join = " u ".join(unions)
        addsubs = [i.insert() for i in self.guides]
        addsubs_dict = {k: i for k, i in zip(self.guide_labelss, addsubs)}
        addsubs_minus = [f"{i} - {i}" for i in addsubs]
        addsubs_u_join = " u ".join(addsubs_minus)
        print(f"comb {long_name} u {unions_u_join} u {addsubs_u_join}")
        handle_name = ""
        if self.handle == "cen":
            handle_name = addsubs[0]
        if self.handle == "tos":
            handle_name = addsubs[1]
        # it shall be removed
        print(f"B {long_name}")
        print(f"oed / {long_name}/{handle_name}")
        location_string = " ".join(map(str, self.location))
        rotation_string = " ".join(map(str, self.rotation))
        print(f"rot {rotation_string}")
        print(f"translate {location_string}")
        print(f"accept")
        bound_box_name = long_name.replace(".c", "-bb.s", 1)
        inserted_dict = {"name": long_name, "bound_box": bound_box_name}
        print(f"bb -c {bound_box_name} {long_name}")
        if api == 0:
            return long_name, bound_box_name
        elif api == 1:
            return inserted_dict | unions_dict | addsubs_dict


# TODO:grouping with bound box to be moved as well :vary important!!!


def blast(object):
    print(f"B {object}")


def oed(lhs, rhs):
    print(f"oed {lhs} {rhs}")


def accept():
    print(f"accept")


class Skell:
    # TODO handle live setter updates
    # vvv used in base slap and sections
    extension = 5000

    def __init__(self, data):
        """------"""
        self.extension = Skell.extension
        collumns_data = data["collumns"]
        rows_data = data["rows"]
        plans_data = data["plans"]
        self.collumns = SequenceDescriptor(**collumns_data)
        self.rows = SequenceDescriptor(**rows_data)
        self.plans = SequenceDescriptor(**plans_data)
        self.descriptors = [self.collumns, self.rows, self.plans]
        self.post = data["post"]
        self.long_beam = data["long_beam"]
        self.cross_beam = data["cross_beam"]
        self.beams = data["beams"]
        self.all_sections = []

        self.nodes = []
        self.vaxs = []
        self.caxs = []
        self.laxs = []
        # ===================
        self.posts = []
        self.lbeams = []
        self.cbeams = []
        # ==================
        self.bb_posts = []
        self.bb_cbeams = []
        self.bb_lbeams = []
        # ===================
        self.sec_plans = []
        self.sec_elevs = []
        self.sec_crosses = []
        # ==================
        self.sec_crosses = []
        self.whole_box = ""

        """
        self.nodes = []
        self.vaxs = []
        self.caxs = []
        self.laxs = []
        self.posts = []
        self.bb_posts = []
        self.cbeams = []
        self.bb_cbeams = []
        self.lbeams = []
        self.bb_lbeams = []
        self.sec_plans = []
        self.sec_elevs = []
        """

    def get_sequences(self):
        return [i.get_squence() for i in self.descriptors]

    def get_ranges(self):
        return [range(i.count) for i in self.descriptors]

    def insert_function(self, i, j, k, collumns, rows, plans):
        # TODO: to be moved to top
        sequances = [collumns, rows, plans]
        node_name = f"{i}-{j}-{k}"
        node_radius = 40
        axis_radius = 10
        vertex = [collumns[i], rows[j], plans[k]]
        name = "node-" + node_name
        node = Sph(name, vertex, node_radius)
        node_name = node.insert()
        self.nodes.append(node_name)
        if k + 1 < self.plans.count:
            name = "vax-" + node_name
            from_p = vertex
            to_p = vertex[:]
            to_p[2] = plans[k + 1]
            vax = RCC.fromto(name, from_p, to_p, axis_radius)
            vax_name = vax.insert()
            self.vaxs.append(vax_name)
            beam = self.find_beam(i, j, k, 2, "p", sequances)
            beam_name, bbox_name = beam.insert()
            self.posts.append(beam_name)
            self.bb_posts.append(bbox_name)
        if j + 1 < self.rows.count and k != 0:
            name = "cax-" + node_name
            from_p = vertex
            to_p = vertex[:]
            to_p[1] = rows[j + 1]
            cax = RCC.fromto(name, from_p, to_p, axis_radius)
            cax_name = cax.insert()
            self.caxs.append(cax_name)
            beam = self.find_beam(i, j, k, 1, "c", sequances)
            beam_name, bbox_name = beam.insert()
            self.cbeams.append(beam_name)
            self.bb_cbeams.append(bbox_name)
        if i + 1 < self.collumns.count and k != 0:
            name = "lax-" + node_name
            from_p = vertex
            to_p = vertex[:]
            to_p[0] = collumns[i + 1]
            lax = RCC.fromto(name, from_p, to_p, axis_radius)
            lax_name = lax.insert()
            self.laxs.append(lax_name)
            beam = self.find_beam(i, j, k, 0, "l", sequances)
            beam_name, bbox_name = beam.insert()
            self.lbeams.append(beam_name)
            self.bb_lbeams.append(bbox_name)

    def find_beam(self, i, j, k, index, direction_indicator, sequances):
        name = ""
        match direction_indicator:
            case "p":
                name = "post"
            case "c":
                name = "cbeam"
            case "l":
                name = "lbeam"
        key = f"{name}-{i}-{j}-{k}"
        dimension_index = [i, j, k][index]
        sequance = sequances[index]
        location = [sequances[0][i], sequances[1][j], sequances[2][k]]
        length = sequance[dimension_index + 1] - sequance[dimension_index]
        section = {}
        if key not in self.beams:
            match direction_indicator:
                case "p":
                    section = self.post
                case "c":
                    section = self.cross_beam
                case "l":
                    section = self.long_beam
        else:
            section = self.beams[key]
        beam = IBeam(
            name=key, length=length, location=location, **section
        )  # pyright: ignore
        return beam

    def insert_base(self):
        sequences = self.get_sequences()
        base_name = "base"
        extension = self.extension
        depth = 2000
        max_x = sequences[0][-1] + extension
        max_y = sequences[1][-1] + extension
        min_x = -extension
        min_y = -extension
        base = RPP(base_name, min_x, max_x, min_y, max_y, -depth, 0)
        return base.insert()

    def make_sections(self):
        self.sec_plans = []
        self.sec_elevs = []
        self.sec_crosses = []
        sequences = self.get_sequences()
        ext = self.extension
        ext_seqs = []
        for seq in sequences:
            new_seq = [seq[0] - ext] + seq + [seq[-1] + ext]
            ext_seqs.append(new_seq)
        # print(ext_seqs)
        model_min_x = ext_seqs[0][0]
        model_max_x = ext_seqs[0][-1]
        model_min_y = ext_seqs[1][0]
        model_max_y = ext_seqs[1][-1]
        model_min_z = ext_seqs[2][0]
        model_max_z = ext_seqs[2][-1]
        whole_box = RPP(
            "whole-box",
            model_min_x,
            model_max_x,
            model_min_y,
            model_max_y,
            model_min_z,
            model_max_z,
        )
        self.whole_box = whole_box.insert()
        for i, val in enumerate(ext_seqs[2]):
            if i + 1 > len(ext_seqs[2]) - 1:
                continue
            plan = RPP(
                f"sec-plan-{i}",
                model_min_x,
                model_max_x,
                model_min_y,
                model_max_y,
                val,
                ext_seqs[2][i + 1],
            )
            plan_name = plan.insert()
            self.sec_plans.append(plan_name)

        for i, val in enumerate(ext_seqs[1]):
            if i + 1 > len(ext_seqs[1]) - 1:
                continue
            elev = RPP(
                f"sec-elev-{i}",
                model_min_x,
                model_max_x,
                val,
                ext_seqs[1][i + 1],
                model_min_z,
                model_max_z,
            )
            elev_name = elev.insert()
            self.sec_elevs.append(elev_name)

        for i, val in enumerate(ext_seqs[0]):
            if i + 1 > len(ext_seqs[0]) - 1:
                continue
            cross = RPP(
                f"sec-cross-{i}",
                val,
                ext_seqs[0][i + 1],
                model_min_y,
                model_max_y,
                model_min_z,
                model_max_z,
            )
            cross_name = cross.insert()
            self.sec_crosses.append(cross_name)

    def insert(self):
        #: v absolute dimensions of columns, rows, and plans
        sequences = self.get_sequences()
        #: v count of levels on all of columns, rows, and plans
        ranges = self.get_ranges()
        #: v nodes and centerlines
        self.nodes = []
        self.vaxs = []
        self.caxs = []
        self.laxs = []
        #: v beams
        self.posts = []
        self.cbeams = []
        self.lbeams = []
        #: v loop over ranges indicies
        for i, j, k in product(*ranges):
            print("#", i, j, k)
            self.insert_function(i, j, k, *sequences)
        base_name = self.insert_base()
        self.make_sections()

        nodes_group = "node.g"
        vax_group = "vax.g"
        cax_group = "cax.g"
        lax_group = "lax.g"
        post_group = "post.g"
        bb_post_group = "bb-post.g"
        cbeam_group = "cbeam.g"
        bb_cbeam_group = "bb-cbeam.g"
        lbeam_group = "lbeam.g"
        bb_lbeam_group = "bb-lbeam.g"
        ax_group = "ax.g"
        beams_group = "beams.g"
        beams_reigion = "beams.r"
        all_group = "all-skell.g"
        sec_plan_group = "sec-plan.g"
        sec_elev_group = "sec-elev.g"
        sec_cross_group = "sec-cross.g"
        sec_rpps_all = "sec_rpps.s"
        all_sec_c = "all-sec.g"
        bb_group = "bb.g"
        skell_group = "skell.g"
        root_groop = "root.g"
        self.names_dict = {
            nodes_group: self.nodes,
            vax_group: self.vaxs,
            cax_group: self.caxs,
            lax_group: self.laxs,
            # ,
            post_group: self.posts,
            lbeam_group: self.lbeams,
            cbeam_group: self.cbeams,
            # ,
            bb_post_group: self.bb_posts,
            bb_cbeam_group: self.bb_cbeams,
            bb_lbeam_group: self.bb_lbeams,
            # ,
            sec_plan_group: self.sec_plans,
            sec_elev_group: self.sec_elevs,
            sec_cross_group: self.sec_crosses,
            beams_group: [post_group, lbeam_group, cbeam_group],
            beams_reigion: [beams_group],
            ax_group: [nodes_group, vax_group, lax_group, cax_group],
            sec_rpps_all: [sec_plan_group, sec_elev_group, sec_cross_group],
            bb_group: [bb_post_group, bb_lbeam_group, bb_cbeam_group],
            skell_group: [ax_group, sec_rpps_all, bb_group, beams_reigion],
            root_groop: [beams_reigion],
            # TODO^^^^must print copy mat command
            # "whole": self.whole_box,
        }
        groups = {
            **self.names_dict
            # sec_cross_group: self.sec_crosses,
        }
        for key, alist in groups.items():
            if key == beams_reigion:
                print(f"r {beams_reigion} u {beams_group}")
                continue
            concated = " ".join(alist)
            print(f"g {key} {concated}")
        print(f"remat  {beams_reigion} {densties.steel_carbon_type_1020_0_2_0_6_c}")
        # TODO:correcting pmater wrong default value
        pmater(beams_reigion, color("cyan"))
        ###blue = color("blue")
        ###print(f'mater {skell_region} "plastic" {blue} 0')
        """#
        all_sections = self.sec_plans + self.sec_elevs + self.sec_crosses
        for secrpp in all_sections:
            sec_name = secrpp[:-2] + ".c"
            # print(f'comb {sec_name} u {secrpp} + {all_group}')
            print(f"comb {sec_name} u {all_group} + {secrpp}")
            self.all_sections.append(sec_name)
        concated = " ".join(self.all_sections)
        print(f"g {all_sec_c} {concated}")
        #"""
        #
        all_sections = self.sec_plans + self.sec_elevs + self.sec_crosses
        for secrpp in all_sections:
            sec_name = secrpp[:-2] + ".c"
            # print(f'comb {sec_name} u {secrpp} + {all_group}')
            print(f"comb {sec_name} u {root_groop} + {secrpp}")
            self.all_sections.append(sec_name)
        concated = " ".join(self.all_sections)
        print(f"g {all_sec_c} {concated}")
        #


if __name__ == "__main__":
    main()
