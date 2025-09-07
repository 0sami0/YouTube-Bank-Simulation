import pygame
import pygame.gfxdraw
import random
import math
import cv2
import numpy as np
import sys

# --- Channel Color Scheme ---
def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

class Colors:
    BACKGROUND = hex_to_rgb("#152B57")
    TEXT = hex_to_rgb("#FFFFFF")
    AXES = hex_to_rgb("#FFFFFF")
    LINE_BLUE = hex_to_rgb("#61AFEF")
    BALANCE_GREEN = hex_to_rgb("#12DA2D")
    RED_LOSS = hex_to_rgb("#C82822")

# --- Simulation Parameters ---
SIMULATION_DAYS = 365
TOTAL_USERS = 100000
OUTPUT_FILENAME = "bank_simulation_section2_corrected_math.mp4"

# Cost & Revenue Parameters
COST_PER_INTERNATIONAL_TRANSFER = 25
MIN_TRANSFERS_PER_DAY, MAX_TRANSFERS_PER_DAY = 100, 2000
MIN_DAILY_OPERATIONAL_COST, MAX_DAILY_OPERATIONAL_COST = 5000, 60000
MIN_FX_SPREAD_PERCENT, MAX_FX_SPREAD_PERCENT = 0.004, 0.007
MIN_AVG_TRANSFER_VALUE, MAX_AVG_TRANSFER_VALUE = 500, 1500

# --- Animation Control ---
FPS = 60
LAYOUT_ANIM_DURATION, PAUSE_DURATION, SIM_ANIM_DURATION, FINAL_PAUSE_DURATION = 1.5, 1.0, 6.0, 2.0
PULSE_ECHO_DURATION_FRAMES, PULSE_TRIGGER_INTERVAL_FRAMES = int(0.7 * FPS), int(1.5 * FPS)
LAYOUT_FRAMES, PAUSE_FRAMES, SIM_FRAMES, FINAL_PAUSE_FRAMES = int(LAYOUT_ANIM_DURATION * FPS), int(PAUSE_DURATION * FPS), int(SIM_ANIM_DURATION * FPS), int(FINAL_PAUSE_DURATION * FPS)
STAGE1_END, STAGE2_END, STAGE3_END, STAGE4_END = LAYOUT_FRAMES, LAYOUT_FRAMES + PAUSE_FRAMES, LAYOUT_FRAMES + PAUSE_FRAMES + SIM_FRAMES, LAYOUT_FRAMES + PAUSE_FRAMES + SIM_FRAMES + FINAL_PAUSE_FRAMES
TOTAL_FRAMES = STAGE4_END

# --- Pygame & Video Output Setup ---
pygame.init()
WIDTH, HEIGHT = 1920, 1080
screen = pygame.Surface((WIDTH, HEIGHT))
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
video_writer = cv2.VideoWriter(OUTPUT_FILENAME, fourcc, FPS, (WIDTH, HEIGHT))

# --- Fonts ---
FONT_LARGE = pygame.font.SysFont('Arial', 60, bold=True)
FONT_MEDIUM = pygame.font.SysFont('Arial', 32)
FONT_AXIS = pygame.font.SysFont('Arial', 18)
FONT_DASHBOARD_LABEL = pygame.font.SysFont('Arial', 28)
FONT_DASHBOARD_VALUE = pygame.font.SysFont('Arial', 36, bold=True)

# --- UPGRADED: Data Pre-calculation with Corrected Monthly Math ---
balance_history = [0]
daily_pnl_history = []
monthly_avg_history = []
current_balance = 0
for day in range(SIMULATION_DAYS):
    transfers_this_day = random.uniform(MIN_TRANSFERS_PER_DAY, MAX_TRANSFERS_PER_DAY)
    transfer_costs = transfers_this_day * COST_PER_INTERNATIONAL_TRANSFER
    operational_costs_this_day = random.uniform(MIN_DAILY_OPERATIONAL_COST, MAX_DAILY_OPERATIONAL_COST)
    total_costs = transfer_costs + operational_costs_this_day
    
    fx_spread_percent = random.uniform(MIN_FX_SPREAD_PERCENT, MAX_FX_SPREAD_PERCENT)
    avg_transfer_value = random.uniform(MIN_AVG_TRANSFER_VALUE, MAX_AVG_TRANSFER_VALUE)
    total_revenue = transfers_this_day * avg_transfer_value * fx_spread_percent
    
    net_daily_pnl = total_revenue - total_costs
    current_balance += net_daily_pnl
    balance_history.append(current_balance)
    daily_pnl_history.append({'revenue': total_revenue, 'costs': -total_costs, 'net': net_daily_pnl})

    start_index = max(0, day - 29)
    recent_days = daily_pnl_history[start_index:day+1]
    
    # CORRECTED: Calculate true monthly averages by multiplying daily avg by 30
    avg_rev = (sum(d['revenue'] for d in recent_days) / len(recent_days)) * 30
    avg_costs = (sum(d['costs'] for d in recent_days) / len(recent_days)) * 30
    avg_net = (sum(d['net'] for d in recent_days) / len(recent_days)) * 30
    monthly_avg_history.append({'revenue': avg_rev, 'costs': avg_costs, 'net': avg_net})

max_abs_balance = max(abs(b) for b in balance_history) if balance_history else 1
max_chart_value = max_abs_balance * 1.1

# --- Animation State & Helper Functions (Unchanged) ---
pulse_effects = []
def ease_in_out_sine(t): return -(math.cos(math.pi * t) - 1) / 2
def draw_text_alpha(surface, text, font, color, pos, alpha, center_x=False):
    if alpha <= 0: return
    text_surface = font.render(text, True, color)
    text_surface.set_alpha(alpha)
    text_rect = text_surface.get_rect();
    if center_x: text_rect.centerx = pos[0];
    else: text_rect.x = pos[0]
    text_rect.y = pos[1]; surface.blit(text_surface, text_rect)
def draw_thick_antialiased_line(surface, color, points, width=5):
    if len(points) < 2: return
    pygame.draw.lines(surface, color, False, points, width)
    for p in points: pygame.gfxdraw.filled_circle(surface, int(p[0]), int(p[1]), width // 2, color)
def draw_chart_elements(surface, chart_rect, chart_origin_y, alpha):
    if alpha <= 0: return
    alpha_color = (*Colors.AXES, alpha)
    pygame.gfxdraw.filled_polygon(surface, [(chart_rect.right, chart_origin_y), (chart_rect.right - 10, chart_origin_y - 5), (chart_rect.right - 10, chart_origin_y + 5)], alpha_color)
    pygame.gfxdraw.filled_polygon(surface, [(chart_rect.left, chart_rect.top), (chart_rect.left - 5, chart_rect.top + 10), (chart_rect.left + 5, chart_rect.top + 10)], alpha_color)
    xlabel = FONT_AXIS.render("Time (Months)", True, Colors.TEXT); xlabel.set_alpha(alpha); surface.blit(xlabel, (chart_rect.right - 70, chart_origin_y - 25))
    rotated_ylabel = pygame.transform.rotate(FONT_AXIS.render("Balance ($)", True, Colors.TEXT), 90); rotated_ylabel.set_alpha(alpha); surface.blit(rotated_ylabel, (chart_rect.left - 30, chart_rect.top + 20))
    max_val_in_millions = max_chart_value / 1_000_000
    draw_text_alpha(surface, " $0", FONT_AXIS, Colors.TEXT, (chart_rect.left - 35, chart_origin_y - 9), alpha)
    draw_text_alpha(surface, f"+${max_val_in_millions:.1f}M", FONT_AXIS, Colors.TEXT, (chart_rect.left + 8, chart_rect.top), alpha)
    draw_text_alpha(surface, f"-${max_val_in_millions:.1f}M", FONT_AXIS, Colors.TEXT, (chart_rect.left + 8, chart_rect.bottom - 20), alpha)
    for month in range(1, 13):
        x_pos = chart_rect.left + (month / 12) * chart_rect.width
        pygame.gfxdraw.line(surface, int(x_pos), int(chart_origin_y - 5), int(x_pos), int(chart_origin_y + 5), alpha_color)
        draw_text_alpha(surface, f"M{month}", FONT_AXIS, Colors.TEXT, (x_pos - 10, chart_origin_y + 15), alpha)

# --- Main Rendering Loop ---
print(f"Starting FINAL render for Section 2 (with Corrected Math): {OUTPUT_FILENAME}...")
for frame_num in range(TOTAL_FRAMES + 1):
    stage_progress, current_day, sim_progress = 0, 0, 0
    if frame_num <= STAGE1_END: stage_progress = ease_in_out_sine(frame_num / STAGE1_END)
    elif frame_num <= STAGE2_END: stage_progress = 1.0
    elif frame_num <= STAGE3_END:
        stage_progress = 1.0
        sim_progress = (frame_num - STAGE2_END) / SIM_FRAMES
        current_day = int(ease_in_out_sine(sim_progress) * SIMULATION_DAYS)
    else:
        stage_progress = 1.0
        sim_progress = 1.0
        current_day = SIMULATION_DAYS
    
    current_day = min(current_day, SIMULATION_DAYS - 1)

    screen.fill(Colors.BACKGROUND)
    
    current_balance_display = balance_history[current_day]
    balance_color = Colors.RED_LOSS if current_balance_display < 0 else Colors.BALANCE_GREEN
    line_color = Colors.RED_LOSS if current_balance_display < 0 else Colors.LINE_BLUE
    dot_color = line_color
    
    title_y = -60 + (140 * stage_progress)
    balance_label = FONT_LARGE.render("Total Balance:", True, Colors.TEXT); screen.blit(balance_label, (80, title_y))
    balance_value = FONT_LARGE.render(f"${int(current_balance_display):,}", True, balance_color); screen.blit(balance_value, (80, title_y + 60))
    day_label = FONT_MEDIUM.render("Day:", True, Colors.TEXT); screen.blit(day_label, (WIDTH - 300, 60))
    day_value = FONT_MEDIUM.render(f"{current_day + 1}/{SIMULATION_DAYS}", True, Colors.TEXT); screen.blit(day_value, (WIDTH - 220, 60))

    chart_rect = pygame.Rect(80, 220, WIDTH * 0.6, HEIGHT - 320)
    chart_origin_y = chart_rect.y + chart_rect.height // 2
    y_axis_end_y = chart_rect.bottom - (chart_rect.height * stage_progress)
    x_axis_end_x = chart_rect.left + (chart_rect.width * stage_progress)
    pygame.draw.line(screen, Colors.AXES, (chart_rect.left, chart_rect.bottom), (chart_rect.left, int(y_axis_end_y)), 2)
    pygame.draw.line(screen, Colors.AXES, (chart_rect.left, chart_origin_y), (int(x_axis_end_x), chart_origin_y), 2)
    alpha_for_fade_in = int(stage_progress * 255)
    draw_chart_elements(screen, chart_rect, chart_origin_y, alpha_for_fade_in)
    
    for echo in list(pulse_effects):
        frames_since_start = frame_num - echo['start_frame']
        if frames_since_start > PULSE_ECHO_DURATION_FRAMES: pulse_effects.remove(echo); continue
        life_progress = frames_since_start / PULSE_ECHO_DURATION_FRAMES
        current_radius = int(echo['max_radius'] * life_progress)
        current_alpha = int(echo['start_alpha'] * (1 - life_progress))
        if current_alpha > 0: pygame.gfxdraw.filled_circle(screen, int(echo['pos'][0]), int(echo['pos'][1]), current_radius, (*echo['color'], current_alpha))

    if frame_num > STAGE2_END:
        points_to_draw = []
        for i, balance in enumerate(balance_history[:current_day + 1]):
            x = chart_rect.left + (i / SIMULATION_DAYS) * chart_rect.width
            y = chart_origin_y - (balance / max_chart_value) * (chart_rect.height / 2)
            points_to_draw.append((x, y))
        if len(points_to_draw) > 1:
            draw_thick_antialiased_line(screen, line_color, points_to_draw, width=5)
            last_point = points_to_draw[-1]
            breathing_factor = (math.sin(frame_num * 0.1) + 1) / 2
            dot_radius = int(6 + breathing_factor * 3)
            pygame.gfxdraw.filled_circle(screen, int(last_point[0]), int(last_point[1]), dot_radius, dot_color)
            if frame_num % PULSE_TRIGGER_INTERVAL_FRAMES == 0:
                for i in range(3): pulse_effects.append({'pos': last_point, 'start_frame': frame_num, 'max_radius': 20 + (i * 15), 'start_alpha': 100 - (i * 20), 'color': dot_color})

    # Fading Monthly Average Dashboard
    if frame_num > STAGE2_END:
        DASHBOARD_X = WIDTH * 0.82
        meter1_y, meter2_y, meter3_y = 300, 500, 700
        
        fade_in_progress = min(1.0, sim_progress / 0.2 if sim_progress > 0 else 0)
        if frame_num > STAGE3_END: fade_in_progress = 1.0
        dashboard_alpha = int(ease_in_out_sine(fade_in_progress) * 255)

        avg_data = monthly_avg_history[current_day]
        avg_revenue = int(avg_data['revenue']); avg_costs = int(avg_data['costs']); avg_net = int(avg_data['net'])
        
        draw_text_alpha(screen, "Monthly Avg. Revenue", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter1_y), dashboard_alpha, center_x=True)
        rev_text = f"+${avg_revenue:,}"; draw_text_alpha(screen, rev_text, FONT_DASHBOARD_VALUE, Colors.BALANCE_GREEN, (DASHBOARD_X, meter1_y + 40), dashboard_alpha, center_x=True)
        
        draw_text_alpha(screen, "Monthly Avg. Costs", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter2_y), dashboard_alpha, center_x=True)
        costs_text = f"${avg_costs:,}"; draw_text_alpha(screen, costs_text, FONT_DASHBOARD_VALUE, Colors.RED_LOSS, (DASHBOARD_X, meter2_y + 40), dashboard_alpha, center_x=True)
        
        net_color = Colors.BALANCE_GREEN if avg_net >= 0 else Colors.RED_LOSS
        draw_text_alpha(screen, "Monthly Avg. Net P&L", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter3_y), dashboard_alpha, center_x=True)
        net_text = f"${avg_net:,}"; draw_text_alpha(screen, net_text, FONT_DASHBOARD_VALUE, net_color, (DASHBOARD_X, meter3_y + 40), dashboard_alpha, center_x=True)

    frame = pygame.surfarray.pixels3d(screen).swapaxes(0, 1)
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    video_writer.write(frame)
    
    sys.stdout.write(f"\rRendering frame {frame_num}/{TOTAL_FRAMES}... ")
    sys.stdout.flush()

video_writer.release()
pygame.quit()
print(f"\nDone! Video saved as {OUTPUT_FILENAME}")