#!/usr/bin/env python3
"""Etapa 2d: botoes na tela do editor para ajustar o TAMANHO da tela do jogo,
simetrico em volta do centro: Altura -, Altura +, Largura -, Largura + (passo de 4 px,
segurar repete) e Fechar. Arrastar com 1 dedo (fora dos botoes) continua movendo a posicao;
o gesto de pinca da tela foi removido.
Roda DEPOIS de patch_etapa2c.py. Uso: patch_etapa2d.py <pasta_do_RetroArch>
"""
import sys

raiz = sys.argv[1]
arquivos = {}


def abrir(arq):
    if arq not in arquivos:
        with open(f"{raiz}/{arq}", encoding="utf-8") as f:
            arquivos[arq] = f.read()
    return arquivos[arq]


def trocar(arq, antigo, novo):
    s = abrir(arq)
    n = s.count(antigo)
    if n != 1:
        sys.exit(f"ERRO: em {arq} o trecho aparece {n} vezes (esperado 1):\n{antigo}")
    arquivos[arq] = s.replace(antigo, novo)


INPUT = "input/input_driver.c"

UI = r'''SALVAR_PLACEHOLDERBOTOES_PLACEHOLDER/* ----- botoes do editor: tamanho da tela do jogo, simetrico em volta do centro ----- */
static int  mod_ui_held   = -1;
static bool mod_ui_held_g = false;
static char mod_ui_title[96];
static int mod_ui_hold_n = 0;
static int mod_ui_timer  = 0;   /* quadros restantes com o painel visivel */

/* 18 retangulos (x, y, largura, altura) em pixels; w=0 = escondido.
 * 0-3 altura/largura, 4 fechar, 5-6 pagina anterior/proxima, 7 titulo (toque = marcar como principal),
 * 8 centralizar, 9 original, 10 salvar novo, 11 sobrescrever, 12 ir para aba Botoes, 13 voltar para aba Tela,
 * 14-15 candidato anterior/proximo, 16 candidato (toque = adicionar), 17 remover botao */
static int mod_ui_rects(int *r)
{
   int bw, bh, gap, x0, y0, k;
   if (mod_win_w <= 0 || mod_win_h <= 0)
      return 0;
   {
      int un = (mod_win_w < mod_win_h) ? mod_win_w : mod_win_h;
      bh  = un * 8 / 100;
      bw  = un * 22 / 100;
   }
   gap = bh / 5;
   x0  = mod_win_w / 2 - bw - gap / 2;
   y0  = mod_win_h / 2 - (7 * bh + 6 * gap) / 2;
   for (k = 0; k < 96; k++)
      r[k] = 0;
#define MOD_R(i, row, col, span) do { \
   r[(i) * 4 + 0] = x0 + (col) * (bw + gap); \
   r[(i) * 4 + 1] = y0 + (row) * (bh + gap); \
   r[(i) * 4 + 2] = (span) * bw + ((span) - 1) * gap; \
   r[(i) * 4 + 3] = bh; } while (0)
   if (mod_grid_open)
   {
      /* caixa: 0 fundo, 1 titulo, 2 area da lista (rolagem), 13 fechar */
      int bxw = (mod_win_w >= mod_win_h) ? mod_win_w * 62 / 100 : mod_win_w * 92 / 100;
      int bxh = (mod_win_w >= mod_win_h) ? mod_win_h * 90 / 100 : mod_win_h * 62 / 100;
      int pad = gap * 2;
      int rh  = (bxh - 2 * pad - 7 * gap) / 8;
      int bx0 = mod_win_w / 2 - bxw / 2;
      int by0 = mod_win_h / 2 - bxh / 2;
      r[0] = bx0;
      r[1] = by0;
      r[2] = bxw;
      r[3] = bxh;
      r[4] = bx0 + pad;
      r[5] = by0 + pad;
      r[6] = bxw - 2 * pad;
      r[7] = rh;
      r[8]  = bx0 + pad;
      r[9]  = by0 + pad + (rh + gap);
      r[10] = bxw - 2 * pad;
      r[11] = 6 * rh + 5 * gap;
      r[13 * 4 + 0] = bx0 + pad;
      r[13 * 4 + 1] = by0 + pad + 7 * (rh + gap);
      r[13 * 4 + 2] = bxw - 2 * pad;
      r[13 * 4 + 3] = rh;
      mod_grid_rh    = rh;
      mod_grid_pitch = rh + gap;
      return 24;
   }
   {
      int ww  = (mod_win_w >= mod_win_h) ? mod_win_w * 40 / 100 : mod_win_w * 84 / 100;
      int pw  = (mod_win_w >= mod_win_h) ? mod_win_w * 46 / 100 : mod_win_w * 92 / 100;
      int rh  = bh * 12 / 10;
      int pad = gap;
      int aw  = bh * 14 / 10;
      int px0 = mod_win_w / 2 - pw / 2;
      int py0 = gap * 2;
      int wx, wy, wh, nrows, ri;
      /* pilula do topo: < nome (N de M) > */
      r[18 * 4 + 0] = px0;  r[18 * 4 + 1] = py0;  r[18 * 4 + 2] = pw;  r[18 * 4 + 3] = bh;
      r[5 * 4 + 0] = px0;   r[5 * 4 + 1] = py0;   r[5 * 4 + 2] = aw;   r[5 * 4 + 3] = bh;
      r[6 * 4 + 0] = px0 + pw - aw; r[6 * 4 + 1] = py0; r[6 * 4 + 2] = aw; r[6 * 4 + 3] = bh;
      r[7 * 4 + 0] = px0 + aw; r[7 * 4 + 1] = py0; r[7 * 4 + 2] = pw - 2 * aw; r[7 * 4 + 3] = bh;
      if (mod_win == 0)
      {
         r[16 * 4 + 0] = mod_win_w / 2 - bw / 2;
         r[16 * 4 + 1] = py0 + bh + gap;
         r[16 * 4 + 2] = bw;
         r[16 * 4 + 3] = bh;
         return 24;
      }
      nrows = 6;
      wh = (mod_win == 1) ? (nrows * rh + 2 * pad) : (2 * pad + 3 * rh + gap + rh * 17 / 10);
      wx = mod_win_w / 2 - ww / 2;
      wy = mod_win_h / 2 - wh / 2;
      if (wy < py0 + bh + gap)
         wy = py0 + bh + gap;
      r[17 * 4 + 0] = wx;  r[17 * 4 + 1] = wy;  r[17 * 4 + 2] = ww;  r[17 * 4 + 3] = wh;
#define MOD_ROW(i, row, half, nhalf) do { \
   int iw_ = (ww - 2 * pad) / (nhalf); \
   r[(i) * 4 + 0] = wx + pad + (half) * iw_; \
   r[(i) * 4 + 1] = wy + pad + (row) * rh; \
   r[(i) * 4 + 2] = iw_; \
   r[(i) * 4 + 3] = rh; } while (0)
      ri = 0;
      if (mod_win == 1)
      {
         MOD_ROW(14, 0, 0, 1);
         MOD_ROW(15, 1, 0, 1);
         MOD_ROW(12, 2, 0, 1);
         MOD_ROW(10, 3, 0, 1);
         MOD_ROW(11, 4, 0, 1);
         MOD_ROW(4,  5, 0, 1);
      }
      else
      {
         int x0w = wx + pad, iw = ww - 2 * pad, sz = rh * 80 / 100, bw2 = (iw - gap) / 2;
         int yb = wy + pad + 3 * rh + gap;
         int ci;
         MOD_ROW(19, 0, 0, 1);
         MOD_ROW(20, 1, 0, 1);
         MOD_ROW(22, 2, 0, 1);
         r[13 * 4 + 0] = x0w + iw - rh;  r[13 * 4 + 1] = wy + pad;  r[13 * 4 + 2] = rh;  r[13 * 4 + 3] = rh;
         for (ci = 0; ci < 2; ci++)
         {
            int ry = wy + pad + (1 + ci) * rh;
            int mn = ci ? 0 : 2, pl = ci ? 1 : 3, vl = ci ? 23 : 21;
            r[mn * 4 + 0] = x0w + iw * 45 / 100 - sz / 2;  r[mn * 4 + 1] = ry + (rh - sz) / 2;
            r[mn * 4 + 2] = sz;  r[mn * 4 + 3] = sz;
            r[pl * 4 + 0] = x0w + iw * 87 / 100 - sz / 2;  r[pl * 4 + 1] = ry + (rh - sz) / 2;
            r[pl * 4 + 2] = sz;  r[pl * 4 + 3] = sz;
            r[vl * 4 + 0] = x0w + iw * 55 / 100;  r[vl * 4 + 1] = ry;
            r[vl * 4 + 2] = iw * 22 / 100;  r[vl * 4 + 3] = rh;
         }
         r[8 * 4 + 0] = x0w;  r[8 * 4 + 1] = yb;  r[8 * 4 + 2] = bw2;  r[8 * 4 + 3] = rh * 17 / 10;
         r[9 * 4 + 0] = x0w + bw2 + gap;  r[9 * 4 + 1] = yb;  r[9 * 4 + 2] = bw2;  r[9 * 4 + 3] = rh * 17 / 10;
      }
#undef MOD_ROW
      (void)ri;
   }
#undef MOD_R
   return 24;
}

/* Chamado pelo desenho dos widgets: devolve quantos botoes ha (0 = editor fechado). */
int input_overlay_editor_ui(int *r, const char **lab, int max)
{
   static const char *nomes[24] =
      { "Altura -", "Altura +", "Largura -", "Largura +", "Fechar",
        "<", ">", NULL, "Centralizar", "Proporcao original",
        "Salvar novo", "Subscrever", "Botoes", "Voltar",
        "Editar botoes da tela", "Redimensionar tela", "Menu", NULL, NULL, NULL,
        NULL, NULL, NULL, NULL };
   int k, n;
   mod_grid_step();
   if (!mod_editor_active)
   {
      mod_grid_open = false;
      mod_grid_down = false;
   }
   mod_temp_tick();
   if (mod_reload_wait > 0 || mod_apply_left > 0)
      mod_reload_check(input_driver_st.overlay_ptr);
   if (!mod_editor_active || mod_editor_wait_close || max < 24)
      return 0;
   n = mod_ui_rects(r);
   for (k = 0; k < n; k++)
      lab[k] = nomes[k];
   {
      input_overlay_t *ol = input_driver_st.overlay_ptr;
      if (mod_grid_open)
      {
         static char hdr[96];
         for (k = 0; k < 24; k++)
            lab[k] = NULL;
         mod_cfg_system_name(ol, hdr, sizeof(hdr));
         lab[1]  = hdr;
         lab[13] = "Fechar";
         return n;
      }
      if (ol && ol->active)
      {
         /* so conta as paginas usadas (as "hidden..." nao aparecem) */
         unsigned vis = 0, pos = 0, pi;
         for (pi = 0; pi < (unsigned)ol->size; pi++)
            if (strncmp(ol->overlays[pi].name, "hidden", 6) != 0)
            {
               vis++;
               if (pi <= (unsigned)ol->index)
                  pos = vis;
            }
         snprintf(mod_ui_title, sizeof(mod_ui_title), "%s%s (%u de %u)",
               (mod_main_name[0] && !strcmp(ol->active->name, mod_main_name)) ? "* " : "",
               ol->active->name, pos, vis);
      }
      else
         snprintf(mod_ui_title, sizeof(mod_ui_title), "?");
      lab[7] = mod_ui_title;
      if (mod_win == 2)
      {
         static char vh[16], vw[16];
         int vx, vy, vw0, vh0;
         mod_vp_get(&vx, &vy, &vw0, &vh0);
         if (vw0 <= 0) vw0 = mod_win_w;
         if (vh0 <= 0) vh0 = mod_win_h;
         snprintf(vw, sizeof(vw), "%d%%", vw0 * 100 / mod_win_w);
         snprintf(vh, sizeof(vh), "%d%%", vh0 * 100 / mod_win_h);
         lab[0] = lab[1] = lab[2] = lab[3] = lab[13] = NULL;
         lab[19] = "Redimensionar Tela";
         lab[20] = "Largura:";
         lab[22] = "Altura:";
         lab[21] = vw;
         lab[23] = vh;
      }
   }
   return n;
}

/* estilo de cada retangulo: 1 janela arredondada, 2 texto a esquerda, 4 seta >, 16 linha embaixo, 32 pilula */
int input_overlay_editor_ui_flags(int i)
{
   int f = 0;
   if (mod_grid_open)
      return (i == 0) ? 1 : 0;
   if (i == 17)
      return 1;
   if (i == 18 || i == 16)
      return 1 | 32;
   if (mod_win == 1)
   {
      if (i == 14 || i == 15 || i == 12 || i == 10 || i == 11 || i == 4)
         f |= 2;
      if (i == 15 || i == 12)
         f |= 4;
      if (i == 14 || i == 15 || i == 12 || i == 10 || i == 11)
         f |= 16;
   }
   else if (mod_win == 2)
   {
      if (i == 19)
         f |= 2 | 16;
      if (i == 20)
         f |= 2;
      if (i == 22)
         f |= 2 | 16;
      if (i >= 0 && i <= 3)
         f |= 128;
      if (i == 8 || i == 9)
         f |= 1 | 64;
   }
   return f;
}

/* icone de cada retangulo: 1 joystick, 2 tela, 3 grade, 4 novo, 5 disquete, 6 X, 7 menos, 8 mais, 9 centralizar */
int input_overlay_editor_ui_icon(int i)
{
   if (mod_grid_open)
      return 0;
   if (mod_win == 1)
   {
      switch (i)
      {
         case 14: return 1;
         case 15: return 2;
         case 12: return 3;
         case 10: return 4;
         case 11: return 5;
         case 4:  return 6;
      }
   }
   else if (mod_win == 2)
   {
      switch (i)
      {
         case 19: return 2;
         case 13: return 6;
         case 0: case 2: return 7;
         case 1: case 3: return 8;
         case 8: return 9;
         case 9: return 2;
      }
   }
   return 0;
}

static int mod_ui_hit(float px, float py)
{
   int r[96];
   int k, n;
   if (!mod_editor_active)
      return -1;
   n = mod_ui_rects(r);
   for (k = n - 1; k >= 0; k--)
      if (k < 17 &&    r[k * 4 + 2] > 0 && px >= (float)r[k * 4 + 0] && px < (float)(r[k * 4 + 0] + r[k * 4 + 2])
          && py >= (float)r[k * 4 + 1] && py < (float)(r[k * 4 + 1] + r[k * 4 + 3]))
         return k;
   for (k = 17; k < n; k++)
      if (   r[k * 4 + 2] > 0 && px >= (float)r[k * 4 + 0] && px < (float)(r[k * 4 + 0] + r[k * 4 + 2])
          && py >= (float)r[k * 4 + 1] && py < (float)(r[k * 4 + 1] + r[k * 4 + 3]))
         return k;
   return -1;
}

/* Vai para a pagina anterior/proxima (pula as de nome "hidden..."). */
static void mod_page_goto(int dir)
{
   input_overlay_t *ol = input_driver_st.overlay_ptr;
   size_t   tries;
   unsigned idx;
   bool     tmp = false;
   if (!ol || ol->size < 2)
      return;
   idx = (unsigned)ol->index;
   for (tries = 0; tries < ol->size; tries++)
   {
      idx = (unsigned)((idx + (dir > 0 ? 1 : ol->size - 1)) % ol->size);
      if (strncmp(ol->overlays[idx].name, "hidden", 6) != 0)
         break;
   }
   if (idx == (unsigned)ol->index
         || strncmp(ol->overlays[idx].name, "hidden", 6) == 0)
      return;
   ol->next_index   = idx;
   command_event(CMD_EVENT_OVERLAY_NEXT, &tmp);
   mod_editor_sel   = -1;
   mod_grp_n        = 0;
}

static void mod_ui_press(int b)
{
   int x, y, w, h;
   if (b == 4)
   {
      static const char msg[] = "Editor de overlay encerrado.";
      mod_editor_active = false;
      mod_editor_sel    = -1;
      mod_editor_pinch  = false;
      command_event(CMD_EVENT_UNPAUSE, NULL);
      runloop_msg_queue_push(msg, sizeof(msg) - 1, 1, 120, true, NULL,
            MESSAGE_QUEUE_ICON_DEFAULT, MESSAGE_QUEUE_CATEGORY_INFO);
      return;
   }
   if (b == 7)
   {
      input_overlay_t *ol = input_driver_st.overlay_ptr;
      if (ol && ol->active)
      {
         strlcpy(mod_main_name, ol->active->name, sizeof(mod_main_name));
         mod_toast("Pagina principal marcada. Vale depois de Salvar.");
      }
      return;
   }
   if (b == 5 || b == 6)
   {
      mod_page_goto(b == 6 ? 1 : -1);
      return;
   }
   if (mod_grid_open)
   {
      if (b == 2 && mod_grid_item >= 0)
      {
         mod_reg_sel   = mod_grid_item;
         mod_grid_open = false;
         mod_win       = 0;
         mod_struct_op(1);
      }
      else if (b == 13)
         mod_grid_open = false;
      return;
   }
   if (b == 13 || b == 16)
   {
      mod_win = 1;
      return;
   }
   if (b == 14 || b == 15)
   {
      mod_win = (b == 14) ? 0 : 2;
      return;
   }
   if (b >= 17)
      return;
   if (b == 12)
   {
      mod_reg_build(input_driver_st.overlay_ptr);
      mod_grid_off    = 0.0f;
      mod_grid_vel    = 0.0f;
      mod_grid_open   = true;
      mod_grid_down   = true;
      mod_grid_moved  = true;
      mod_grid_b      = -1;
      return;
   }
   if (b == 10 || b == 11)
   {
      mod_save_cfg(b == 11);
      return;
   }
   mod_vp_get(&x, &y, &w, &h);
   switch (b)
   {
      /* x,y sao deslocamento da ancora (centro): ao mudar w/h a imagem ja cresce
       * para os dois lados sozinha, entao x,y NAO mudam. */
      case 0: h -= 4; break;
      case 1: h += 4; break;
      case 2: w -= 4; break;
      case 3: w += 4; break;
      case 8: x = 0; y = 0; break;
      case 9:
      {
         /* proporcao original do jogo (a do nucleo), a maior que cabe na tela, centralizada */
         video_driver_state_t *vs = video_state_get_ptr();
         float asp = vs->av_info.geometry.aspect_ratio;
         if (asp <= 0.0f && vs->av_info.geometry.base_height)
            asp = (float)vs->av_info.geometry.base_width
                / (float)vs->av_info.geometry.base_height;
         if (asp <= 0.0f || mod_win_w <= 0 || mod_win_h <= 0)
            return;
         w = mod_win_w;
         h = (int)((float)w / asp);
         if (h > mod_win_h)
         {
            h = mod_win_h;
            w = (int)((float)h * asp);
         }
         x = 0;
         y = 0;
         break;
      }
      default: return;
   }
   mod_vp_set(x, y, w, h);
}

static int mod_grid_maxoff(void)
{
   int cand[MOD_REG_MAX];
   int nc = mod_reg_cand(input_driver_st.overlay_ptr, cand, MOD_REG_MAX);
   int mx = nc * mod_grid_pitch - (mod_grid_pitch - mod_grid_rh) - mod_grid_vh;
   return (mx > 0) ? mx : 0;
}

/* inercia: chamado a cada quadro desenhado */
static void mod_grid_step(void)
{
   if (!mod_grid_open || mod_grid_down)
      return;
   if (mod_grid_vel > 0.4f || mod_grid_vel < -0.4f)
   {
      int mx = mod_grid_maxoff();
      mod_grid_off += mod_grid_vel;
      mod_grid_vel *= 0.94f;
      if (mod_grid_off < 0.0f)
      {
         mod_grid_off = 0.0f;
         mod_grid_vel = 0.0f;
      }
      if (mod_grid_off > (float)mx)
      {
         mod_grid_off = (float)mx;
         mod_grid_vel = 0.0f;
      }
   }
   else
      mod_grid_vel = 0.0f;
}

static void mod_grid_touch(float px, float py)
{
   int r[72];
   if (mod_ui_rects(r) <= 0)
      return;
   mod_grid_vh = r[11];
   if (!mod_grid_down)
   {
      mod_grid_down  = true;
      mod_grid_moved = false;
      mod_grid_b     = mod_ui_hit(px, py);
      mod_grid_item  = -1;
      if (mod_grid_b == 2 && mod_grid_pitch > 0)
      {
         int cand[MOD_REG_MAX];
         int nc = mod_reg_cand(input_driver_st.overlay_ptr, cand, MOD_REG_MAX);
         int rel = (int)py - r[9] + (int)mod_grid_off;
         int it  = rel / mod_grid_pitch;
         if (rel >= 0 && it < nc && (rel % mod_grid_pitch) < mod_grid_rh)
            mod_grid_item = it;
      }
      mod_grid_sy  = (int)py;
      mod_grid_s0  = (int)mod_grid_off;
      mod_grid_lpy = py;
      mod_grid_vel = 0.0f;
      return;
   }
   {
      float dy = py - (float)mod_grid_sy;
      if (dy > 14.0f || dy < -14.0f)
         mod_grid_moved = true;
      if (mod_grid_moved)
      {
         int mx = mod_grid_maxoff();
         float no = (float)mod_grid_s0 - dy;
         if (no < 0.0f)
            no = 0.0f;
         if (no > (float)mx)
            no = (float)mx;
         mod_grid_off = no;
         mod_grid_vel = 0.6f * mod_grid_vel + 0.4f * (mod_grid_lpy - py);
      }
      mod_grid_lpy = py;
   }
}

static void mod_grid_release(void)
{
   if (!mod_grid_down)
      return;
   mod_grid_down = false;
   if (!mod_grid_open || mod_grid_moved)
      return;
   if (mod_grid_b < 0)
   {
      mod_grid_open = false;
      return;
   }
   mod_ui_press(mod_grid_b);
}

'''

import os
UI = UI.replace('BOTOES_PLACEHOLDER', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'botoes_cfg.c.txt'), encoding='utf-8').read())
UI = UI.replace('SALVAR_PLACEHOLDER', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salvar_cfg.c.txt'), encoding='utf-8').read())

# 0) 3 dedos tambem despausa; tamanho da janela atualizado a cada leitura (vertical/horizontal)
trocar(
    INPUT,
    "      mod_editor_pinch  = false;\n      runloop_msg_queue_push(msg, sizeof(msg) - 1, 1, 120, true, NULL,",
    "      mod_editor_pinch  = false;\n      command_event(CMD_EVENT_UNPAUSE, NULL);\n      runloop_msg_queue_push(msg, sizeof(msg) - 1, 1, 120, true, NULL,",
)
trocar(
    INPUT,
    "      mod_raw_y[kk] = (float)VIDEO_POS_Y(st->touch[kk]);\n   }\n",
    "      mod_raw_y[kk] = (float)VIDEO_POS_Y(st->touch[kk]);\n   }\n"
    "   {\n"
    "      struct video_viewport vp2;\n"
    "      memset(&vp2, 0, sizeof(vp2));\n"
    "      if (video_driver_get_viewport_info(&vp2))\n"
    "      {\n"
    "         mod_win_w = (int)VIDEO_SCALE_W(vp2.full_dims);\n"
    "         mod_win_h = (int)VIDEO_SCALE_H(vp2.full_dims);\n"
    "      }\n"
    "   }\n",
)

trocar(
    INPUT,
    "   {\n      struct video_viewport vp2;\n",
    "   {\n      struct video_viewport vp2;\n",
)

trocar(
    INPUT,
    "         mod_editor_seed_screen();\n",
    "         mod_editor_seed_screen();\n         mod_ui_timer = 300;\n         mod_win = 1;\n         mod_snap_take(input_driver_st.overlay_ptr);\n",
)

# 1) funcoes dos botoes, antes de mod_editor_frame (depois do bloco da tela)
trocar(
    INPUT,
    "/* Uma vez por leitura de toques; count = dedos na tela. */\n",
    UI + "/* Uma vez por leitura de toques; count = dedos na tela. */\n",
)

# 2) soltou os dedos: libera o botao segurado
trocar(
    INPUT,
    "      mod_editor_screen = false;\n      mod_grp_n         = 0;\n",
    "      mod_editor_screen = false;\n      mod_ui_held       = -1;\n      mod_tap_block     = false;\n      mod_grid_release();\n      mod_grp_n         = 0;\n",
)

# 3) toque do dedo 0: primeiro ve se pegou um botao do editor
trocar(
    INPUT,
    "   if (idx == 0)\n   {\n      mod_editor_x0 = x;\n      mod_editor_y0 = y;\n",
    "   if (idx == 0)\n   {\n      mod_editor_x0 = x;\n      mod_editor_y0 = y;\n"
    "\n"
    "      if (mod_editor_sel < 0 && !mod_editor_screen)\n"
    "      {\n"
    "         float upx, upy;\n"
    "         int   ub;\n"
    "         mod_scr_finger(0, &upx, &upy);\n"
    "         if (mod_grid_open)\n"
    "         {\n"
    "            mod_grid_touch(upx, upy);\n"
    "            return;\n"
    "         }\n"
    "         ub = mod_ui_hit(upx, upy);\n"
    "         if (ub >= 0 && (mod_ui_held < 0 || mod_ui_held == ub))\n"
    "         {\n"
    "            if (mod_ui_held != ub)\n"
    "            {\n"
    "               mod_ui_held   = ub;\n"
    "               mod_ui_held_g = mod_grid_open;\n"
    "               mod_ui_hold_n = 0;\n"
    "               mod_ui_press(ub);\n"
    "            }\n"
    "            else\n"
    "            {\n"
    "               mod_ui_hold_n++;\n"
    "               if ((ub < 4) && !mod_ui_held_g && mod_ui_hold_n > 24 && (mod_ui_hold_n % 4) == 0)\n"
    "                  mod_ui_press(ub);\n"
    "            }\n"
    "            return;\n"
    "         }\n"
    "         if (mod_ui_held >= 0)\n"
    "            return;\n"
    "      }\n",
)

# 4) sem pinca para a tela (o tamanho e pelos botoes)
trocar(
    INPUT,
    "   else if (idx == 1 && mod_editor_screen)\n   {\n      mod_screen_pinch(!mod_editor_pinch);\n      mod_editor_pinch = true;\n   }\n",
    "   else if (idx == 1 && mod_editor_screen)\n   {\n      /* tamanho da tela: pelos botoes do editor */\n   }\n",
)

# 5) novo aviso
trocar(
    INPUT,
    '"Editor: toque num botao ou na tela do jogo. 1 dedo move, 2 dedos mudam o tamanho. 3 dedos ou Voltar saem.";',
    '"Editor: arraste botoes ou a tela do jogo. Botoes no centro mudam o tamanho. Voltar sai.";',
)

# ---------------------------------------------------------------- desenho nos widgets
WID = "gfx/gfx_widgets.c"
DESENHO = r'''   /* MOD: botoes do editor de overlay (tamanho da tela do jogo) */
   {
      extern int input_overlay_editor_ui(int *r, const char **lab, int max);
      extern bool input_overlay_editor_grid_open(void);
      extern int  input_overlay_editor_ui_flags(int i);
      extern int  input_overlay_editor_ui_icon(int i);
      int         ur[24 * 4];
      const char *ulab[24];
      int         un = input_overlay_editor_ui(ur, ulab, 24);
      if (un > 0)
      {
         int      ui, ui2;
         int      out_w = (int)VIDEO_SCALE_W(output_dims);
         int      out_h = (int)VIDEO_SCALE_H(output_dims);
         int      lay_w = (int)VIDEO_SCALE_W(video_info->dims);
         int      lay_h = (int)VIDEO_SCALE_H(video_info->dims);
         float    fill[16] = {
            0.05f, 0.05f, 0.10f, 0.78f,
            0.05f, 0.05f, 0.10f, 0.78f,
            0.05f, 0.05f, 0.10f, 0.78f,
            0.05f, 0.05f, 0.10f, 0.78f,
         };
         float    fill_bg[16] = {
            0.16f, 0.17f, 0.19f, 0.97f, 0.16f, 0.17f, 0.19f, 0.97f,
            0.16f, 0.17f, 0.19f, 0.97f, 0.16f, 0.17f, 0.19f, 0.97f,
         };
         float    fill_row[16] = {
            0.32f, 0.33f, 0.36f, 1.0f, 0.32f, 0.33f, 0.36f, 1.0f,
            0.32f, 0.33f, 0.36f, 1.0f, 0.32f, 0.33f, 0.36f, 1.0f,
         };
         float    fill_win[16], fill_line[16], fill_sep[16], fill_box[16], fill_btn[16], fill_pur[16], fill_wht[16];
         bool     gmode = input_overlay_editor_grid_open();
         {
            int ci;
            for (ci = 0; ci < 4; ci++)
            {
               fill_win[ci * 4 + 0]  = 0.06f; fill_win[ci * 4 + 1]  = 0.07f; fill_win[ci * 4 + 2]  = 0.11f; fill_win[ci * 4 + 3]  = 0.82f;
               fill_line[ci * 4 + 0] = 1.0f;  fill_line[ci * 4 + 1] = 1.0f;  fill_line[ci * 4 + 2] = 1.0f;  fill_line[ci * 4 + 3] = 0.40f;
               fill_box[ci * 4 + 0] = 0.15f; fill_box[ci * 4 + 1] = 0.15f; fill_box[ci * 4 + 2] = 0.21f; fill_box[ci * 4 + 3] = 0.95f;
               fill_btn[ci * 4 + 0] = 0.22f; fill_btn[ci * 4 + 1] = 0.22f; fill_btn[ci * 4 + 2] = 0.31f; fill_btn[ci * 4 + 3] = 0.95f;
               fill_pur[ci * 4 + 0] = 0.62f; fill_pur[ci * 4 + 1] = 0.48f; fill_pur[ci * 4 + 2] = 1.0f;  fill_pur[ci * 4 + 3] = 1.0f;
               fill_wht[ci * 4 + 0] = 1.0f;  fill_wht[ci * 4 + 1] = 1.0f;  fill_wht[ci * 4 + 2] = 1.0f;  fill_wht[ci * 4 + 3] = 1.0f;
               fill_sep[ci * 4 + 0]  = 1.0f;  fill_sep[ci * 4 + 1]  = 1.0f;  fill_sep[ci * 4 + 2]  = 1.0f;  fill_sep[ci * 4 + 3]  = 0.45f;
            }
         }
         if (out_w > 0 && out_h > 0)
         {
            gfx_display_blend_begin(dispctx, userdata);
            /* passo 0: fundos das janelas; passo 1: linhas, caixas e icones por cima */
            for (ui2 = 0; ui2 < un * 2; ui2++)
            {
               int pass = ui2 / un;
               int bx, by, bw, bh, fl;
               ui = ui2 % un;
               bx = ur[ui * 4 + 0] * lay_w / out_w;
               by = ur[ui * 4 + 1] * lay_h / out_h;
               bw = ur[ui * 4 + 2] * lay_w / out_w;
               bh = ur[ui * 4 + 3] * lay_h / out_h;
               fl = input_overlay_editor_ui_flags(ui);
               if (bw <= 0)
                  continue;
               if ((fl & 1) && ((pass == 0) == !(fl & 64)))
               {
                  /* janela arredondada: fundo transparente + contorno fino */
                  int rad = (fl & 32) ? bh / 2 : (fl & 64) ? (bh * 15 / 100) : ((lay_w < lay_h ? lay_w : lay_h) * 3 / 100);
                  int yy, lim = (bw < bh ? bw : bh) / 2;
                  float *cfill = (fl & 64) ? fill_box : fill_win;
                  if (rad > lim)
                     rad = lim;
                  if (rad < 2)
                     rad = 2;
                  for (yy = 0; yy < rad; yy += 2)
                  {
                     int sh = (yy + 2 <= rad) ? 2 : rad - yy;
                     int k2;
                     for (k2 = 0; k2 < 2; k2++)
                     {
                        float dc = (float)rad - ((float)yy + (float)sh * 0.5f);
                        float dn = (float)rad - (float)(yy + sh);
                        int   in0 = rad - (int)sqrtf((float)rad * (float)rad - dc * dc);
                        int   in1 = rad - (int)sqrtf((float)rad * (float)rad - dn * dn);
                        int   sy  = (k2 == 0) ? (by + yy) : (by + bh - yy - sh);
                        int   seg = in0 - in1 + 2;
                        gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                              bx + in0, sy, VIDEO_SCALE_PACK(bw - 2 * in0, sh),
                              video_info->dims, cfill, NULL);
                        if (yy == 0)
                           seg = bw - 2 * in0;
                        if (seg > bw - 2 * in0)
                           seg = bw - 2 * in0;
                        if (yy == 0)
                        {
                           gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                                 bx + in0, sy, VIDEO_SCALE_PACK(seg, 2),
                                 video_info->dims, fill_line, NULL);
                        }
                        else
                        {
                           gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                                 bx + in0, sy, VIDEO_SCALE_PACK(seg, sh),
                                 video_info->dims, fill_line, NULL);
                           gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                                 bx + bw - in0 - seg, sy, VIDEO_SCALE_PACK(seg, sh),
                                 video_info->dims, fill_line, NULL);
                        }
                     }
                  }
                  if (bh - 2 * rad > 0)
                  {
                     gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                           bx, by + rad, VIDEO_SCALE_PACK(bw, bh - 2 * rad),
                           video_info->dims, cfill, NULL);
                     gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                           bx, by + rad, VIDEO_SCALE_PACK(2, bh - 2 * rad),
                           video_info->dims, fill_line, NULL);
                     gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                           bx + bw - 2, by + rad, VIDEO_SCALE_PACK(2, bh - 2 * rad),
                           video_info->dims, fill_line, NULL);
                  }
               }
               if (pass == 1 && (fl & 16) && !gmode)
                  gfx_display_draw_quad(p_disp, userdata, video_info->dims,
                        bx + bw * 4 / 100, by + bh - 1,
                        VIDEO_SCALE_PACK(bw * 92 / 100, (lay_h >= 1000) ? 2 : 1),
                        video_info->dims, fill_sep, NULL);
               if (pass == 1 && (fl & 128))
                  mod_ui_disk(p_disp, userdata, video_info->dims,
                        bx + bw / 2, by + bh / 2, bw / 2, fill_btn);
               {
                  int ik = (gmode || pass == 0) ? 0 : input_overlay_editor_ui_icon(ui);
                  if (ik)
                  {
                     int is, ix, iy;
                     if (fl & 128)
                        is = bw * 50 / 100;
                     else if (ui == 13)
                        is = bh * 40 / 100;
                     else if (fl & 64)
                        is = bh * 38 / 100;
                     else
                        is = bh * 46 / 100;
                     if ((fl & 128) || ui == 13)
                     {
                        ix = bx + (bw - is) / 2;
                        iy = by + (bh - is) / 2;
                     }
                     else if (fl & 64)
                     {
                        ix = bx + (bw - is) / 2;
                        iy = by + bh * 12 / 100;
                     }
                     else
                     {
                        ix = bx + bh * 30 / 100;
                        iy = by + (bh - is) / 2;
                     }
                     mod_ui_icon(p_disp, userdata, video_info->dims, ik, ix, iy, is,
                           (ik >= 6 && ik <= 8) ? fill_wht : fill_pur);
                  }
               }
            }
            gfx_display_blend_end(dispctx, userdata);
            /* lista rolavel dos botoes (com recorte) */
            {
               extern int  input_overlay_editor_item_count(void);
               extern bool input_overlay_editor_item(int i, const char **lab, const char **img);
               extern void input_overlay_editor_grid_metrics(int *rh, int *pitch, int *off);
               extern bool image_texture_load(struct texture_image *img, const char *path);
               static char      mod_tex_path[16][1024];
               static uintptr_t mod_tex_id[16];
               static unsigned  mod_tex_age[16];
               static unsigned  mod_tex_clk = 0;
               int ti;
               if (!gmode)
               {
                  for (ti = 0; ti < 16; ti++)
                     if (mod_tex_id[ti])
                     {
                        video_driver_texture_unload(&mod_tex_id[ti]);
                        mod_tex_id[ti]      = 0;
                        mod_tex_path[ti][0] = '\0';
                     }
               }
               else
               {
                  int cnt = input_overlay_editor_item_count();
                  int rh, pitch, off, i;
                  int vx = ur[8]  * lay_w / out_w;
                  int vy = ur[9]  * lay_h / out_h;
                  int vw = ur[10] * lay_w / out_w;
                  int vh = ur[11] * lay_h / out_h;
                  input_overlay_editor_grid_metrics(&rh, &pitch, &off);
                  rh    = rh    * lay_h / out_h;
                  pitch = pitch * lay_h / out_h;
                  off   = off   * lay_h / out_h;
                  mod_tex_clk++;
                  gfx_widgets_flush_text(video_info->dims,
                        &p_dispwidget->gfx_widget_fonts.regular);
                  gfx_display_scissor_begin(p_disp, userdata, video_info->dims,
                        vx, vy, VIDEO_SCALE_PACK(vw, vh));
                  gfx_display_blend_begin(dispctx, userdata);
                  if (cnt == 0)
                  {
                     gfx_display_draw_text(
                           p_dispwidget->gfx_widget_fonts.regular.font,
                           "Nenhum botao encontrado no .cfg",
                           (float)(vx + vw / 2), (float)(vy + rh * 65 / 100),
                           video_info->dims, 0xFFFFFFFF, TEXT_ALIGN_CENTER,
                           1.0f, false, 0.0f, false);
                     p_dispwidget->gfx_widget_fonts.regular.usage_count++;
                  }
                  for (i = 0; i < cnt; i++)
                  {
                     const char *lb = NULL, *ip = NULL;
                     int iy = vy + i * pitch - off;
                     int sl;
                     if (iy + rh < vy || iy > vy + vh)
                        continue;
                     if (!input_overlay_editor_item(i, &lb, &ip))
                        continue;
                     if (ip)
                     {
                        for (sl = 0; sl < 16; sl++)
                           if (mod_tex_id[sl] && !strcmp(mod_tex_path[sl], ip))
                              break;
                        if (sl == 16)
                        {
                           struct texture_image ti_img;
                           int old = 0;
                           for (sl = 0; sl < 16 && mod_tex_id[sl]; sl++)
                              if (mod_tex_age[sl] < mod_tex_age[old])
                                 old = sl;
                           if (sl == 16)
                           {
                              sl = old;
                              video_driver_texture_unload(&mod_tex_id[sl]);
                              mod_tex_id[sl] = 0;
                           }
                           memset(&ti_img, 0, sizeof(ti_img));
                           ti_img.supports_rgba = (video_driver_get_disp_flags() & VIDEO_FLAG_USE_RGBA) ? true : false;
                           if (image_texture_load(&ti_img, ip))
                           {
                              if (!video_driver_texture_load(&ti_img,
                                    TEXTURE_FILTER_MIPMAP_LINEAR, &mod_tex_id[sl]))
                                 mod_tex_id[sl] = 0;
                              image_texture_free(&ti_img);
                           }
                           strlcpy(mod_tex_path[sl], ip, sizeof(mod_tex_path[sl]));
                           if (!mod_tex_id[sl])
                              mod_tex_path[sl][0] = '\0';
                        }
                        if (sl < 16 && mod_tex_id[sl])
                        {
                           float white[16] = {
                              1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f,
                              1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f };
                           int side = rh * 80 / 100;
                           mod_tex_age[sl] = mod_tex_clk;
                           gfx_widgets_draw_icon(userdata, p_disp, video_info->dims,
                                 VIDEO_SCALE_PACK(side, side), mod_tex_id[sl],
                                 (float)(vx + rh * 10 / 100), (float)(iy + rh * 10 / 100),
                                 0.0f, 1.0f, 0.0f, white);
                        }
                     }
                     gfx_display_draw_text(
                           p_dispwidget->gfx_widget_fonts.regular.font, lb,
                           (float)(vx + rh * 110 / 100), (float)(iy + rh * 65 / 100),
                           video_info->dims, 0xFFFFFFFF, TEXT_ALIGN_LEFT,
                           1.0f, false, 0.0f, false);
                     p_dispwidget->gfx_widget_fonts.regular.usage_count++;
                  }
                  gfx_display_blend_end(dispctx, userdata);
                  gfx_widgets_flush_text(video_info->dims,
                        &p_dispwidget->gfx_widget_fonts.regular);
                  if (dispctx && dispctx->scissor_end)
                     dispctx->scissor_end(userdata,
                           gfx_display_output_dims(p_disp, video_info->dims));
               }
            }
            for (ui = 0; ui < un; ui++)
            {
               int bx = ur[ui * 4 + 0] * lay_w / out_w;
               int by = ur[ui * 4 + 1] * lay_h / out_h;
               int bw = ur[ui * 4 + 2] * lay_w / out_w;
               int bh = ur[ui * 4 + 3] * lay_h / out_h;
               if (bw <= 0 || !ulab[ui])
                  continue;
               {
                  int fl = gmode ? 0 : input_overlay_editor_ui_flags(ui);
                  int hasic = gmode ? 0 : input_overlay_editor_ui_icon(ui);
                  int lx = (gmode && ui >= 2 && ui < 8) ? (bx + bh * 110 / 100)
                         : ((fl & 2) ? (bx + bh * (hasic ? 110 : 40) / 100) : (bx + bw / 2));
                  int left = (gmode && ui >= 2 && ui < 8) || (fl & 2);
                  gfx_display_draw_text(
                        p_dispwidget->gfx_widget_fonts.regular.font,
                        ulab[ui], (float)lx, (float)(by + bh * ((fl & 64) ? 88 : 65) / 100),
                        video_info->dims, 0xFFFFFFFF,
                        left ? TEXT_ALIGN_LEFT : TEXT_ALIGN_CENTER,
                        1.0f, false, 0.0f, false);
                  p_dispwidget->gfx_widget_fonts.regular.usage_count++;
                  if (fl & 4)
                  {
                     gfx_display_draw_text(
                           p_dispwidget->gfx_widget_fonts.regular.font,
                           ">", (float)(bx + bw - bh * 40 / 100),
                           (float)(by + bh * 65 / 100),
                           video_info->dims, 0xFFFFFFFF, TEXT_ALIGN_RIGHT,
                           1.0f, false, 0.0f, false);
                     p_dispwidget->gfx_widget_fonts.regular.usage_count++;
                  }
               }
            }
            gfx_widgets_flush_text(video_info->dims,
                  &p_dispwidget->gfx_widget_fonts.regular);
         }
      }
   }

'''
AJUDA = r'''/* MOD: desenho dos icones do editor de overlay (so com retangulos) */
static void mod_ui_q(gfx_display_t *d, void *u, unsigned dims, int x, int y, int w, int h, float *c)
{
   if (w <= 0 || h <= 0)
      return;
   gfx_display_draw_quad(d, u, dims, x, y, VIDEO_SCALE_PACK(w, h), dims, c, NULL);
}

static void mod_ui_disk(gfx_display_t *d, void *u, unsigned dims, int cx, int cy, int rad, float *c)
{
   int yy;
   for (yy = -rad; yy < rad; yy += 2)
   {
      float v = (float)rad * (float)rad - (float)(yy + 1) * (float)(yy + 1);
      int   hw = (v > 0.0f) ? (int)sqrtf(v) : 0;
      mod_ui_q(d, u, dims, cx - hw, cy + yy, 2 * hw, 2, c);
   }
}

static void mod_ui_line(gfx_display_t *d, void *u, unsigned dims, int x0, int y0, int x1, int y1, int t, float *c)
{
   int dx = x1 - x0, dy = y1 - y0, n, i, st = (t / 2 > 1) ? t / 2 : 1;
   n = ((dx < 0 ? -dx : dx) > (dy < 0 ? -dy : dy)) ? (dx < 0 ? -dx : dx) : (dy < 0 ? -dy : dy);
   n = n / st;
   if (n < 1)
      n = 1;
   for (i = 0; i <= n; i++)
      mod_ui_q(d, u, dims, x0 + dx * i / n - t / 2, y0 + dy * i / n - t / 2, t, t, c);
}

static void mod_ui_box(gfx_display_t *d, void *u, unsigned dims, int x, int y, int w, int h, int t, float *c)
{
   mod_ui_q(d, u, dims, x, y, w, t, c);
   mod_ui_q(d, u, dims, x, y + h - t, w, t, c);
   mod_ui_q(d, u, dims, x, y, t, h, c);
   mod_ui_q(d, u, dims, x + w - t, y, t, h, c);
}

static void mod_ui_icon(gfx_display_t *d, void *u, unsigned dims, int kind, int x, int y, int s, float *c)
{
   int t = s / 11;
   if (t < 2)
      t = 2;
   switch (kind)
   {
      case 1: /* joystick */
         mod_ui_q(d, u, dims, x + s * 15 / 100, y + s * 78 / 100, s * 70 / 100, s * 16 / 100, c);
         mod_ui_q(d, u, dims, x + s / 2 - t, y + s * 30 / 100, 2 * t, s * 50 / 100, c);
         mod_ui_disk(d, u, dims, x + s / 2, y + s * 24 / 100, s * 22 / 100, c);
         break;
      case 2: /* tela */
         mod_ui_box(d, u, dims, x, y + s * 8 / 100, s, s * 64 / 100, t, c);
         mod_ui_q(d, u, dims, x + s * 42 / 100, y + s * 72 / 100, s * 16 / 100, s * 12 / 100, c);
         mod_ui_q(d, u, dims, x + s * 25 / 100, y + s * 84 / 100, s * 50 / 100, t, c);
         break;
      case 3: /* grade */
         mod_ui_q(d, u, dims, x, y, s * 44 / 100, s * 44 / 100, c);
         mod_ui_q(d, u, dims, x + s * 56 / 100, y, s * 44 / 100, s * 44 / 100, c);
         mod_ui_q(d, u, dims, x, y + s * 56 / 100, s * 44 / 100, s * 44 / 100, c);
         mod_ui_q(d, u, dims, x + s * 56 / 100, y + s * 56 / 100, s * 44 / 100, s * 44 / 100, c);
         break;
      case 4: /* novo (folha com mais) */
         mod_ui_box(d, u, dims, x + s * 14 / 100, y, s * 72 / 100, s, t, c);
         mod_ui_q(d, u, dims, x + s / 2 - t / 2, y + s * 28 / 100, t, s * 44 / 100, c);
         mod_ui_q(d, u, dims, x + s * 28 / 100, y + s / 2 - t / 2, s * 44 / 100, t, c);
         break;
      case 5: /* disquete */
         mod_ui_box(d, u, dims, x + s * 6 / 100, y + s * 6 / 100, s * 88 / 100, s * 88 / 100, t, c);
         mod_ui_q(d, u, dims, x + s * 28 / 100, y + s * 6 / 100, s * 44 / 100, s * 26 / 100, c);
         mod_ui_q(d, u, dims, x + s * 26 / 100, y + s * 56 / 100, s * 48 / 100, s * 38 / 100, c);
         break;
      case 6: /* X */
         mod_ui_line(d, u, dims, x + t, y + t, x + s - t, y + s - t, t + 1, c);
         mod_ui_line(d, u, dims, x + s - t, y + t, x + t, y + s - t, t + 1, c);
         break;
      case 7: /* menos */
         mod_ui_q(d, u, dims, x + s * 10 / 100, y + s / 2 - t / 2, s * 80 / 100, t + 1, c);
         break;
      case 8: /* mais */
         mod_ui_q(d, u, dims, x + s * 10 / 100, y + s / 2 - t / 2, s * 80 / 100, t + 1, c);
         mod_ui_q(d, u, dims, x + s / 2 - t / 2, y + s * 10 / 100, t + 1, s * 80 / 100, c);
         break;
      case 9: /* centralizar (cantos) */
      {
         int a = s * 32 / 100;
         mod_ui_q(d, u, dims, x, y, a, t, c);                 mod_ui_q(d, u, dims, x, y, t, a, c);
         mod_ui_q(d, u, dims, x + s - a, y, a, t, c);         mod_ui_q(d, u, dims, x + s - t, y, t, a, c);
         mod_ui_q(d, u, dims, x, y + s - t, a, t, c);         mod_ui_q(d, u, dims, x, y + s - a, t, a, c);
         mod_ui_q(d, u, dims, x + s - a, y + s - t, a, t, c); mod_ui_q(d, u, dims, x + s - t, y + s - a, t, a, c);
         break;
      }
   }
}

'''
trocar(
    WID,
    "static void gfx_widgets_frame_state(void *data)\n{",
    AJUDA + "static void gfx_widgets_frame_state(void *data)\n{",
)
trocar(
    WID,
    "#ifdef HAVE_TRANSLATE\n   /* AI Service overlay */\n",
    DESENHO + "#ifdef HAVE_TRANSLATE\n   /* AI Service overlay */\n",
)

# 4b: declaracoes, selecao (toque triplo remove), checagem do recarregamento
trocar(
    INPUT,
    "static float mod_grp_py = 0.0f;\n",
    "static float mod_grp_py = 0.0f;\n"
    "static int   mod_rm_grp[MOD_MAX_GRP];\n"
    "static int   mod_rm_n       = 0;\n"
    "static int   mod_rm_page    = -1;\n"
    "static bool  mod_rm_confirm = false;\n"
    "static int   mod_tap_n      = 0;\n"
    "static int   mod_tap_key    = -1;\n"
    "static int   mod_tap_pg     = -1;\n"
    "static unsigned mod_tap_fr  = 0;\n"
    "static unsigned mod_tap_now = 0;\n"
    "static float mod_tap_x      = 0.0f;\n"
    "static float mod_tap_y      = 0.0f;\n"
    "static bool  mod_tap_block  = false;\n",
)
trocar(
    INPUT,
    "      if (mod_editor_sel < 0 && !mod_editor_screen)\n      {\n         size_t i;\n",
    "      if (mod_editor_sel < 0 && !mod_editor_screen && !mod_tap_block)\n      {\n         size_t i;\n",
)
trocar(
    INPUT,
    "         if (mod_editor_sel >= 0)\n            mod_build_group(ol->active, mod_editor_sel);\n",
    "         if (mod_editor_sel >= 0)\n         {\n            int gk, gmin = 1 << 30;\n"
    "            mod_build_group(ol->active, mod_editor_sel);\n"
    "            memcpy(mod_rm_grp, mod_grp, sizeof(mod_rm_grp));\n"
    "            mod_rm_n       = mod_grp_n;\n"
    "            mod_rm_page    = (int)ol->index;\n"
    "            for (gk = 0; gk < mod_grp_n; gk++)\n"
    "               if (mod_grp[gk] < gmin)\n"
    "                  gmin = mod_grp[gk];\n"
    "            if (gmin == mod_tap_key && mod_rm_page == mod_tap_pg\n"
    "                  && mod_tap_now - mod_tap_fr < 90)\n"
    "               mod_tap_n++;\n"
    "            else\n"
    "               mod_tap_n = 1;\n"
    "            mod_tap_key = gmin;\n"
    "            mod_tap_pg  = mod_rm_page;\n"
    "            mod_tap_fr  = mod_tap_now;\n"
    "            mod_tap_x   = x;\n"
    "            mod_tap_y   = y;\n"
    "            if (mod_tap_n >= 3)\n"
    "            {\n"
    "               mod_tap_n      = 0;\n"
    "               mod_tap_key    = -1;\n"
    "               mod_tap_block  = true;\n"
    "               mod_editor_sel = -1;\n"
    "               mod_grp_n      = 0;\n"
    "               mod_struct_op(2);\n"
    "            }\n         }\n",
)
trocar(
    INPUT,
    "         float ddx = (x - mod_editor_grab_dx) - t->x_shift;\n",
    "         float ddx = (x - mod_editor_grab_dx) - t->x_shift;\n"
    "         if (fabsf(x - mod_tap_x) > 0.02f || fabsf(y - mod_tap_y) > 0.02f)\n"
    "            mod_tap_n = 0;\n",
)
trocar(
    INPUT,
    "   input_overlay_set_eightway_diagonal_sensitivity();\n\n   /* Trigger viewport recalculation",
    "   input_overlay_set_eightway_diagonal_sensitivity();\n   if (!(ol->flags & INPUT_OVERLAY_IS_OSK))\n      mod_apply_main_page(ol);\n\n   /* Trigger viewport recalculation",
)
trocar(
    INPUT,
    "   if (!want_hidden && overlay_cached)\n   {\n      input_overlay_swap_with_cached();\n      return;\n   }\n",
    "   if (!want_hidden && overlay_cached)\n   {\n      input_overlay_swap_with_cached();\n      if (input_st->overlay_ptr && !(input_st->overlay_ptr->flags & INPUT_OVERLAY_IS_OSK))\n         mod_apply_main_page(input_st->overlay_ptr);\n      return;\n   }\n",
)
trocar(
    INPUT,
    "      const input_overlay_state_t *st)\n{\n   int kk;\n",
    "      const input_overlay_state_t *st)\n{\n   int kk;\n   mod_tap_now++;\n   mod_reload_check(ol);\n",
)
trocar(
    INPUT,
    "         if (mod_ui_held >= 0)\n            return;\n",
    "         if (mod_ui_held >= 0 || mod_grid_open)\n            return;\n"
    "         if (mod_win != 0)\n         {\n            mod_win = 0;\n            mod_tap_block = true;\n            return;\n         }\n",
)

for arq, conteudo in arquivos.items():
    with open(f"{raiz}/{arq}", "w", encoding="utf-8") as f:
        f.write(conteudo)
    print("ok:", arq)
