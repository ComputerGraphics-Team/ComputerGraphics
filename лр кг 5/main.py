import math

import numpy as np
from PIL import Image, ImageTk
from random import randint
import tkinter as tk
from math import floor, sqrt
from math import cos, sin
from numba import njit

@njit(cache=True)
def render_model(img_mat, f, v, vn,  z_bufer, matchab, smechenie_x, smechenie_y, flag, a2, u_t, v_t, vt, texture):
    for ind in range(len(f)):
        i = f[ind]
        t0, t1, t2 = vt[ind]
        x0 = v[i[0]][0]
        y0 = v[i[0]][1]
        z0 = v[i[0]][2]
        x1 = v[i[1]][0]
        y1 = v[i[1]][1]
        z1 = v[i[1]][2]
        x2 = v[i[2]][0]
        y2 = v[i[2]][1]
        z2 = v[i[2]][2]
        ut0, vt0 = u_t[t0], v_t[t0]
        ut1, vt1 = u_t[t1], v_t[t1]
        ut2, vt2 = u_t[t2], v_t[t2]
        cosinus = ne_normalno(x0, x1, x2, y0, y1, y2, z0, z1, z2)
        l = [0, 0, 1]
        I0 = l[0] * vn[i[0]][0] + l[1] * vn[i[0]][1] + l[2] * vn[i[0]][2]
        I1 = l[0] * vn[i[1]][0] + l[1] * vn[i[1]][1] + l[2] * vn[i[1]][2]
        I2 = l[0] * vn[i[2]][0] + l[1] * vn[i[2]][1] + l[2] * vn[i[2]][2]

        if flag:
            px0 = x0 * a2 / z0 + smechenie_x
            py0 = - y0 * a2 / z0 + smechenie_y
            px1 = x1 * a2 / z1 + smechenie_x
            py1 =  - y1 * a2 / z1 + smechenie_y
            px2 = x2 * a2 / z2 + smechenie_x
            py2 = - y2 * a2 / z2 + smechenie_y
        else:
            px0 = x0 * matchab + smechenie_x
            py0 = - y0 * matchab + smechenie_y
            px1 = x1 * matchab + smechenie_x
            py1 = - y1 * matchab + smechenie_y
            px2 = x2 * matchab + smechenie_x
            py2 = - y2 * matchab + smechenie_y
        pramougolnic(px0, px1, px2, py0, py1, py2, z0, z1, z2, I0, I1, I2, z_bufer, img_mat, cosinus, ut0, ut1, ut2, vt0, vt1, vt2, texture)

class Scena:
    def __init__(self, file_name = 'cat.obj'):
        file = open(file_name)
        self.v = []
        self.f = []
        self.vt = []
        self.u_t = []
        self.v_t = []

        for s in file:
            sp = s.split()
            if not sp:
                continue
            if sp[0] == 'v':
                self.v.append([float(sp[1]), float(sp[2]), float(sp[3])])
            elif sp[0] == 'f':
                self.f.append([int(sp[1].split('/')[0]) - 1, int(sp[2].split('/')[0]) - 1, int(sp[3].split('/')[0]) - 1])
                self.vt.append([int(sp[1].split('/')[1]) - 1, int(sp[2].split('/')[1]) - 1, int(sp[3].split('/')[1]) - 1])
            elif sp[0] == 'vt':
                self.u_t.append(float(sp[1]))
                self.v_t.append(float(sp[2]))
        self.v = np.asarray(self.v, dtype=np.float64)
        self.f = np.asarray(self.f, dtype=np.int64)
        self.vn = [[0, 0, 0] for i in range(len(self.v))]
        self.vn = np.asarray(self.vn, dtype=np.float64)
        self.vt = np.asarray(self.vt, dtype=np.int64)
        self.u_t = np.asarray(self.u_t, dtype=np.float64)
        self.v_t = np.asarray(self.v_t, dtype=np.float64)
        for i in self.f:
            x0 = (self.v[i[0]][0])
            y0 = (self.v[i[0]][1])
            z0 = (self.v[i[0]][2])
            x1 = (self.v[i[1]][0])
            y1 = (self.v[i[1]][1])
            z1 = (self.v[i[1]][2])
            x2 = (self.v[i[2]][0])
            y2 = (self.v[i[2]][1])
            z2 = (self.v[i[2]][2])

            ux, uy, uz = x1 - x2, y1 - y2, z1 - z2
            vx, vy, vz = x1 - x0, y1 - y0, z1 - z0

            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            self.vn[i[0]][0] += nx
            self.vn[i[0]][1] += ny
            self.vn[i[0]][2] += nz
            self.vn[i[1]][0] += nx
            self.vn[i[1]][1] += ny
            self.vn[i[1]][2] += nz
            self.vn[i[2]][0] += nx
            self.vn[i[2]][1] += ny
            self.vn[i[2]][2] += nz

        for i in range (len(self.vn)):
            nx, ny, nz = self.vn[i]
            lenth = sqrt(nx**2 + ny**2 + nz**2)
            self.vn[i][0] = self.vn[i][0] / lenth
            self.vn[i][1] = self.vn[i][1] / lenth
            self.vn[i][2] = self.vn[i][2] / lenth

        #[print(i) for i in self.u_t]

class Renderer:
    def __init__(self, matchab, dlina, shirina, a2, texture):
        self.matchab = matchab
        self.a2 = a2
        self.dlina = dlina
        self.shirina = shirina
        self.smechenie_x = shirina / 2
        self.smechenie_y = dlina / 2
        self.img_mat = np.zeros((dlina, shirina, 3), dtype=np.uint8)
        self.z_bufer = np.full((dlina, shirina), np.inf, dtype=np.float32)
        self.alfa, self.beta, self.gamma = 0, math.pi, 0
        self.tx, self.ty, self.tz = 0, 0, 0
        self.flag = False
        self.texture = texture

    def render(self, scena):
        self.img_mat.fill(0)
        self.z_bufer.fill(np.inf)
        self.T = np.array([self.tx, self.ty, self.tz])
        R_x = np.array([
            [1, 0, 0],
            [0, cos(self.alfa), sin(self.alfa)],
            [0, -sin(self.alfa), cos(self.alfa)]
        ])
        R_y = np.array([
            [cos(self.beta), 0, sin(self.beta)],
            [0, 1, 0],
            [-sin(self.beta), 0, cos(self.beta)]
        ])
        R_z = np.array([
            [cos(self.gamma), sin(self.gamma), 0],
            [-sin(self.gamma), cos(self.gamma), 0],
            [0, 0, 1]
        ])
        R = R_x @ R_y @ R_z

        new_v = np.array(scena.v)
        new_v = (R @ new_v.T).T + self.T
        new_vn = scena.vn @ R.T

        render_model(self.img_mat, scena.f, new_v, new_vn, self.z_bufer, self.matchab,
                     self.smechenie_x, self.smechenie_y, self.flag, self.a2, scena.u_t, scena.v_t, scena.vt, self.texture)

class App:
    def __init__(self, scene, renderer, win_w, win_h):
        self.scene = scene
        self.renderer = renderer

        # Оставляем как есть
        # Окно верхнего уровня
        self.root = tk.Tk()
        # Размеры окна
        self.root.geometry(f"{win_w}x{win_h}")
        # Область для рисования внутри окна
        self.canvas = tk.Canvas(self.root, bg='black', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.canvas.focus_set()
        # Обновление изображения при изменении размеров окна
        self.canvas.bind('<Configure>', lambda e: self._refit())
        # Привязка обработчика клавиш
        self.root.bind('<Key>', self.on_key)

        # Изображение внутри окна
        self.photo = None
        self.full_image = None

        self.render()

    def on_key(self, event):
        k = event.keysym
        #мб добавить что-то
        if k == 'plus':
            self.renderer.matchab *= 1.1#мб вынести
            self.renderer.a2 *= 1.1
        elif k == 'minus':
            self.renderer.matchab /= 1.1
            self.renderer.a2 /= 1.1
        elif k == 'space':
            self.full_image.save('test.png')
            return 'break'
        elif k == 'r':
            self.renderer.beta += math.pi / 10
        elif k == 'l':
            self.renderer.beta -= math.pi / 10
        elif k == '6':
            self.renderer.tx += 100
        elif k == '4':
            self.renderer.tx -= 100
        elif k == '2':
            self.renderer.ty -= 100
        elif k == '8':
            self.renderer.ty += 100
        elif k == 'p':
            self.renderer.tz = 1000
            self.renderer.flag = True
        elif k == 'n':
            self.renderer.tz = 0
            self.renderer.flag = False
        else:
            return
        self.render()
        # Не обрабатываем дальше – return 'brake'
        return 'break'

    def render(self):
        self.renderer.render(self.scene)
        self.full_image = Image.fromarray(self.renderer.img_mat)
        self._refit()

    # скопировать как есть
    def _refit(self):
        # Если ещё не отрендерилось, пропускаем
        if self.full_image is None: return
        # Ширина и высота области для рисования
        ww = self.canvas.winfo_width()
        wh = self.canvas.winfo_height()
        # Если вдруг сделали область слишком маленькой
        if ww < 10 or wh < 10: return
        # Вписать с сохранением пропорций
        s = min(ww / self.renderer.shirina, wh / self.renderer.dlina)
        dw = max(1, int(self.renderer.shirina * s))
        dh = max(1, int(self.renderer.dlina * s))
        disp = self.full_image.resize((dw, dh), Image.BILINEAR)
        # Очень важно сохранить ImageTk.PhotoImage(disp) в поле класса
        # Если оно будет локальным, то удалится после выхода сборщиком мусора
        self.photo = ImageTk.PhotoImage(disp)
        self.canvas.delete('all')
        self.canvas.create_image(ww // 2, wh // 2, image=self.photo)

    # скопировать как есть
    def run(self):
        self.root.mainloop()

@njit(cache=True)
def baritsentricheskie_koord(x, y, x0, y0, x1, y1, x2, y2):
    lambda_nol = ((x - x2) * (y1 - y2) - (x1 - x2) * (y - y2)) / ((x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2))
    lambda_odin = ((x0 - x2) * (y - y2) - (x - x2) * (y0 - y2)) / ((x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2))
    lamda_dva = 1.0 - lambda_nol - lambda_odin
    return lambda_nol, lambda_odin, lamda_dva

@njit(cache=True)
def pramougolnic(px0 ,px1, px2, py0, py1, py2, z0, z1, z2, I0, I1, I2, z_bufer, img_mat, cosinus, ut0, ut1, ut2, vt0, vt1, vt2, texture):
    xmin, ymin = int(min(min(px0, px1), px2)), int(min(min(py0, py1), py2))
    xmax, ymax = int(max(max(px0, px1), px2)), int(max(max(py0, py1), py2))
    h, w = img_mat.shape[0:2]
    texture_h, texture_w = texture.shape[0:2]
    if (xmin < 0): xmin = 0
    if (ymin < 0): ymin = 0
    if (xmax > w-1): xmax = w-1
    if (ymax > h-1): ymax = h-1
    treug = (px0 - px2) * (py1 - py2) - (px1 - px2) * (py0 - py2)
    if treug == 0.0:
        return

    if cosinus < 0:
        for i in range(xmin, xmax + 1):
            for j in range(ymin, ymax + 1):
                lambda_nol, lambda_odin, lamda_dva = baritsentricheskie_koord(i + 0.5, j + 0.5, px0, py0, px1, py1, px2, py2)
                #I = -255 * (lambda_nol * I0 + lambda_odin * I1 + lamda_dva * I2)
                if min(min(lambda_nol, lambda_odin), lamda_dva) >= 0:
                    z_koordinata = lambda_nol * z0 + lambda_odin * z1 + lamda_dva * z2
                    if z_koordinata < z_bufer[j, i]:
                        strashno = [texture_w * (lambda_nol * ut0 + lambda_odin * ut1 + lamda_dva * ut2),
                                    texture_h * (1-(lambda_nol * vt0 + lambda_odin * vt1 + lamda_dva * vt2))]
                        tx = int(round(strashno[0]))
                        ty = int(round(strashno[1]))

                        if tx < 0:
                            tx = 0
                        elif tx >= texture_w:
                            tx = texture_w - 1

                        if ty < 0:
                            ty = 0
                        elif ty >= texture_h:
                            ty = texture_h - 1

                        z_bufer[j, i] = z_koordinata
                        img_mat[j, i] = texture[ty, tx]

@njit(cache=True)
def ne_normalno(x0, x1, x2, y0, y1, y2, z0, z1, z2):
    ux, uy, uz = x1 - x2, y1 - y2, z1 - z2
    vx, vy, vz = x1 - x0, y1 - y0, z1 - z0

    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx

    dlina_n_normalno = sqrt(nx * nx + ny * ny + nz * nz)
    cosinus = nz / dlina_n_normalno
    return cosinus

def main():
    machtab = 5.0
    a2 = 5000.0
    image_width = 8000
    image_height = 8000
    window_width = 1000
    window_height = 1000
    texture = np.array(Image.open('cat-atlas.jpg'))

    scena = Scena()
    renderer = Renderer(machtab, image_height, image_width, a2, texture)
    app = App(scena, renderer, window_width, window_height)

    app.full_image.save('orig.png')
    app.run()

if __name__ == '__main__':
    main()

