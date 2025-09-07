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
OUTPUT_FILENAME = "bank_simulation_section6_corrected_math.mp4"

# Cost & Revenue Parameters
COST_PER_INTERNATIONAL_TRANSFER = 25
MIN_TRANSFERS_PER_DAY, MAX_TRANSFERS_PER_DAY = 100, 2000
MIN_DAILY_OPERATIONAL_COST, MAX_DAILY_OPERATIONAL_COST = 5000, 60000
MIN_FX_SPREAD_PERCENT, MAX_FX_SPREAD_PERCENT = 0.004, 0.007
MIN_AVG_TRANSFER_VALUE, MAX_AVG_TRANSFER_VALUE = 500, 1500
MIN_ACTIVE_USER_PERCENT, MAX_ACTIVE_USER_PERCENT = 0.50, 0.70
MIN_TRANSACTIONS_PER_USER, MAX_TRANSACTIONS_PER_USER = 0.8, 1.2
MIN_AVG_TRANSACTION_VALUE_INTERCHANGE, MAX_AVG_TRANSACTION_VALUE_INTERCHANGE = 35, 60
MIN_INTERCHANGE_FEE_PERCENT, MAX_INTERCHANGE_FEE_PERCENT = 0.006, 0.010
MONTHLY_TRAVELERS = 10000
MIN_INSURANCE_PURCHASE_RATE, MAX_INSURANCE_PURCHASE_RATE = 0.10, 0.20
MIN_INSURANCE_PRICE, MAX_INSURANCE_PRICE = 40, 70
MIN_INSURANCE_COMMISSION, MAX_INSURANCE_COMMISSION = 0.20, 0.35
SUBSCRIPTION_PRICE_MONTHLY = 9.99
MIN_FINAL_ADOPTION_RATE, MAX_FINAL_ADOPTION_RATE = 0.05, 0.10
MIN_AVG_DEPOSIT, MAX_AVG_DEPOSIT = 3000, 5000
LOAN_TO_DEPOSIT_RATIO = 0.85
NET_INTEREST_MARGIN_ANNUAL = 0.035

# --- Animation Control ---
FPS = 60
LAYOUT_ANIM_DURATION, PAUSE_DURATION, SIM_ANIM_DURATION, FINAL_PAUSE_DURATION = 1.5, 1.0, 6.0, 2.0
BREAKEVEN_PAUSE_DURATION = 2.0
PULSE_ECHO_DURATION_FRAMES, PULSE_TRIGGER_INTERVAL_FRAMES = int(0.7 * FPS), int(1.5 * FPS)
LAYOUT_FRAMES, PAUSE_FRAMES, SIM_FRAMES, FINAL_PAUSE_FRAMES = int(LAYOUT_ANIM_DURATION * FPS), int(PAUSE_DURATION * FPS), int(SIM_ANIM_DURATION * FPS), int(FINAL_PAUSE_DURATION * FPS)
BREAKEVEN_PAUSE_FRAMES = int(BREAKEVEN_PAUSE_DURATION * FPS)
STAGE1_END, STAGE2_END, STAGE3_END, STAGE4_END = LAYOUT_FRAMES, LAYOUT_FRAMES + PAUSE_FRAMES, LAYOUT_FRAMES + PAUSE_FRAMES + SIM_FRAMES, LAYOUT_FRAMES + PAUSE_FRAMES + SIM_FRAMES + FINAL_PAUSE_FRAMES
TOTAL_FRAMES = STAGE4_END

# --- Pygame, Fonts, etc. ---
pygame.init()
WIDTH, HEIGHT = 1920, 1080
screen = pygame.Surface((WIDTH, HEIGHT))
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
video_writer = cv2.VideoWriter(OUTPUT_FILENAME, fourcc, FPS, (WIDTH, HEIGHT))
FONT_LARGE = pygame.font.SysFont('Arial', 60, bold=True)
FONT_MEDIUM = pygame.font.SysFont('Arial', 32)
FONT_AXIS = pygame.font.SysFont('Arial', 18)
FONT_DASHBOARD_LABEL = pygame.font.SysFont('Arial', 22)
FONT_DASHBOARD_VALUE = pygame.font.SysFont('Arial', 28, bold=True)
FONT_EVENT = pygame.font.SysFont('Arial', 24, bold=True)

# --- Data Pre-calculation with Corrected Math ---
balance_history = [-1]; daily_pnl_history = []; monthly_avg_history = []
current_balance = -1
final_adoption_rate = random.uniform(MIN_FINAL_ADOPTION_RATE, MAX_FINAL_ADOPTION_RATE)
breakeven_day = None
for day in range(SIMULATION_DAYS):
    total_costs, fx_revenue, interchange_revenue, insurance_revenue, daily_subscription_revenue, nim_revenue = 0,0,0,0,0,0
    transfers_this_day = random.uniform(MIN_TRANSFERS_PER_DAY, MAX_TRANSFERS_PER_DAY)
    operational_costs_this_day = random.uniform(MIN_DAILY_OPERATIONAL_COST, MAX_DAILY_OPERATIONAL_COST)
    total_costs = (transfers_this_day * COST_PER_INTERNATIONAL_TRANSFER) + operational_costs_this_day
    if day > 0:
        fx_revenue = transfers_this_day * random.uniform(MIN_AVG_TRANSFER_VALUE, MAX_AVG_TRANSFER_VALUE) * random.uniform(MIN_FX_SPREAD_PERCENT, MAX_FX_SPREAD_PERCENT)
        active_users = TOTAL_USERS * random.uniform(MIN_ACTIVE_USER_PERCENT, MAX_ACTIVE_USER_PERCENT)
        total_transactions = active_users * random.uniform(MIN_TRANSACTIONS_PER_USER, MAX_TRANSACTIONS_PER_USER)
        avg_transaction_value = random.uniform(MIN_AVG_TRANSACTION_VALUE_INTERCHANGE, MAX_AVG_TRANSACTION_VALUE_INTERCHANGE)
        interchange_revenue = total_transactions * avg_transaction_value * random.uniform(MIN_INTERCHANGE_FEE_PERCENT, MAX_INTERCHANGE_FEE_PERCENT)
        if (day + 1) % 30 == 0:
            num_buyers = MONTHLY_TRAVELERS * random.uniform(MIN_INSURANCE_PURCHASE_RATE, MAX_INSURANCE_PURCHASE_RATE)
            price = random.uniform(MIN_INSURANCE_PRICE, MAX_INSURANCE_PRICE)
            commission = random.uniform(MIN_INSURANCE_COMMISSION, MAX_INSURANCE_COMMISSION)
            insurance_revenue = num_buyers * price * commission
        current_adoption_rate = (day / SIMULATION_DAYS) * final_adoption_rate
        subscribed_users = TOTAL_USERS * current_adoption_rate
        daily_subscription_revenue = (subscribed_users * SUBSCRIPTION_PRICE_MONTHLY) / 30
        total_deposits = TOTAL_USERS * random.uniform(MIN_AVG_DEPOSIT, MAX_AVG_DEPOSIT)
        nim_revenue = (total_deposits * LOAN_TO_DEPOSIT_RATIO * NET_INTEREST_MARGIN_ANNUAL) / SIMULATION_DAYS
    
    total_revenue = fx_revenue + interchange_revenue + insurance_revenue + daily_subscription_revenue + nim_revenue
    net_daily_pnl = total_revenue - total_costs
    prev_balance = current_balance
    current_balance += net_daily_pnl
    balance_history.append(current_balance)
    
    if prev_balance < 0 and current_balance >= 0 and breakeven_day is None:
        breakeven_day = day

    daily_pnl_history.append({'fx_revenue': fx_revenue, 'interchange_revenue': interchange_revenue, 'insurance_revenue': insurance_revenue, 'subscription_revenue': daily_subscription_revenue, 'nim_revenue': nim_revenue, 'costs': -total_costs, 'net': net_daily_pnl})
    start_index = max(0, day - 29)
    recent_days = daily_pnl_history[start_index:day+1]
    
    # CORRECTED: Multiplied all daily averages by 30
    monthly_avg_history.append({
        'fx_revenue': (sum(d['fx_revenue'] for d in recent_days) / len(recent_days)) * 30,
        'interchange_revenue': (sum(d['interchange_revenue'] for d in recent_days) / len(recent_days)) * 30,
        'insurance_revenue': (sum(d['insurance_revenue'] for d in recent_days) / len(recent_days)) * 30,
        'subscription_revenue': (sum(d['subscription_revenue'] for d in recent_days) / len(recent_days)) * 30,
        'nim_revenue': (sum(d['nim_revenue'] for d in recent_days) / len(recent_days)) * 30,
        'costs': (sum(d['costs'] for d in recent_days) / len(recent_days)) * 30,
        'net': (sum(d['net'] for d in recent_days) / len(recent_days)) * 30
    })

max_abs_balance = max(abs(b) for b in balance_history) if balance_history else 1
max_chart_value = max_abs_balance * 1.1

# --- Animation State ---
pulse_effects = []; breakeven_event_frame = -1

# --- Helper Functions (unchanged) ---
def ease_in_out_sine(t): return -(math.cos(math.pi * t) - 1) / 2
# ... (rest of helpers are the same)
def draw_text_alpha(surface, text, font, color, pos, alpha, center_x=False):
    if alpha <= 0: return
    text_surface = font.render(text, True, color); text_surface.set_alpha(alpha)
    text_rect = text_surface.get_rect();
    if center_x: text_rect.centerx = pos[0]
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
print(f"Starting GRAND FINALE render (Corrected Math): {OUTPUT_FILENAME}...")
for frame_num in range(TOTAL_FRAMES + 1):
    stage_progress, current_day, sim_progress = 0, 0, 0
    
    adjusted_frame_num = frame_num
    if breakeven_day is not None and breakeven_event_frame != -1 and frame_num >= breakeven_event_frame:
        if frame_num < breakeven_event_frame + BREAKEVEN_PAUSE_FRAMES:
            adjusted_frame_num = breakeven_event_frame
        else:
            adjusted_frame_num = frame_num - BREAKEVEN_PAUSE_FRAMES

    if adjusted_frame_num <= STAGE1_END: stage_progress = ease_in_out_sine(adjusted_frame_num / STAGE1_END)
    elif adjusted_frame_num <= STAGE2_END: stage_progress = 1.0
    elif adjusted_frame_num <= STAGE3_END:
        stage_progress = 1.0; sim_progress = (adjusted_frame_num - STAGE2_END) / SIM_FRAMES
        current_day = int(ease_in_out_sine(sim_progress) * SIMULATION_DAYS)
    else:
        stage_progress = 1.0; sim_progress = 1.0; current_day = SIMULATION_DAYS
    
    current_day = min(current_day, SIMULATION_DAYS - 1)
    
    if breakeven_day is not None and current_day > breakeven_day and breakeven_event_frame == -1:
        breakeven_event_frame = frame_num
        TOTAL_FRAMES += BREAKEVEN_PAUSE_FRAMES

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
    
    if breakeven_event_frame != -1 and frame_num >= breakeven_event_frame:
        event_progress = min(1.0, (frame_num - breakeven_event_frame) / (FPS * 0.5))
        event_alpha = int(ease_in_out_sine(event_progress) * 255)
        breakeven_x = chart_rect.left + (breakeven_day / SIMULATION_DAYS) * chart_rect.width
        pygame.gfxdraw.line(screen, int(breakeven_x), chart_rect.top, int(breakeven_x), chart_rect.bottom, (*Colors.LINE_BLUE, event_alpha))
        label_text = f"BREAK-EVEN: DAY {breakeven_day}"; draw_text_alpha(screen, label_text, FONT_EVENT, Colors.LINE_BLUE, (breakeven_x + 15, chart_origin_y - 40), event_alpha)

    # Fading Stacked Dashboard
    if frame_num > STAGE2_END:
        DASHBOARD_X = WIDTH * 0.84; meter_start_y = 220; meter_spacing = 130;
        fade_in_progress = min(1.0, sim_progress / 0.2 if sim_progress > 0 else 0)
        if frame_num > STAGE3_END: fade_in_progress = 1.0
        dashboard_alpha = int(ease_in_out_sine(fade_in_progress) * 255)

        avg_data = monthly_avg_history[current_day]
        avg_fx = int(avg_data['fx_revenue']); avg_interchange = int(avg_data['interchange_revenue']); avg_insurance = int(avg_data['insurance_revenue'])
        avg_subs = int(avg_data['subscription_revenue']); avg_nim = int(avg_data['nim_revenue']); avg_costs = int(avg_data['costs']); avg_net = int(avg_data['net'])
        
        draw_text_alpha(screen, "Monthly Avg. FX Revenue", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y), dashboard_alpha, center_x=True)
        fx_text = f"+${avg_fx:,}"; draw_text_alpha(screen, fx_text, FONT_DASHBOARD_VALUE, Colors.BALANCE_GREEN, (DASHBOARD_X, meter_start_y + 30), dashboard_alpha, center_x=True)
        draw_text_alpha(screen, "Monthly Avg. Interchange", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y + meter_spacing*1), dashboard_alpha, center_x=True)
        interchange_text = f"+${avg_interchange:,}"; draw_text_alpha(screen, interchange_text, FONT_DASHBOARD_VALUE, Colors.BALANCE_GREEN, (DASHBOARD_X, meter_start_y + meter_spacing*1 + 30), dashboard_alpha, center_x=True)
        draw_text_alpha(screen, "Monthly Avg. Insurance", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y + meter_spacing*2), dashboard_alpha, center_x=True)
        insurance_text = f"+${avg_insurance:,}"; draw_text_alpha(screen, insurance_text, FONT_DASHBOARD_VALUE, Colors.BALANCE_GREEN, (DASHBOARD_X, meter_start_y + meter_spacing*2 + 30), dashboard_alpha, center_x=True)
        draw_text_alpha(screen, "Monthly Avg. Subscriptions", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y + meter_spacing*3), dashboard_alpha, center_x=True)
        subs_text = f"+${avg_subs:,}"; draw_text_alpha(screen, subs_text, FONT_DASHBOARD_VALUE, Colors.BALANCE_GREEN, (DASHBOARD_X, meter_start_y + meter_spacing*3 + 30), dashboard_alpha, center_x=True)
        draw_text_alpha(screen, "Monthly Avg. NIM Revenue", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y + meter_spacing*4), dashboard_alpha, center_x=True)
        nim_text = f"+${avg_nim:,}"; draw_text_alpha(screen, nim_text, FONT_DASHBOARD_VALUE, Colors.BALANCE_GREEN, (DASHBOARD_X, meter_start_y + meter_spacing*4 + 30), dashboard_alpha, center_x=True)
        draw_text_alpha(screen, "Monthly Avg. Costs", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y + meter_spacing*5), dashboard_alpha, center_x=True)
        costs_text = f"${avg_costs:,}"; draw_text_alpha(screen, costs_text, FONT_DASHBOARD_VALUE, Colors.RED_LOSS, (DASHBOARD_X, meter_start_y + meter_spacing*5 + 30), dashboard_alpha, center_x=True)
        net_color = Colors.BALANCE_GREEN if avg_net >= 0 else Colors.RED_LOSS
        draw_text_alpha(screen, "Monthly Avg. Net P&L", FONT_DASHBOARD_LABEL, Colors.TEXT, (DASHBOARD_X, meter_start_y + meter_spacing*6), dashboard_alpha, center_x=True)
        net_text = f"${avg_net:,}"; draw_text_alpha(screen, net_text, FONT_DASHBOARD_VALUE, net_color, (DASHBOARD_X, meter_start_y + meter_spacing*6 + 30), dashboard_alpha, center_x=True)

    frame = pygame.surfarray.pixels3d(screen).swapaxes(0, 1)
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    video_writer.write(frame)
    
    sys.stdout.write(f"\rRendering frame {frame_num}/{TOTAL_FRAMES}... ")
    sys.stdout.flush()

video_writer.release()
pygame.quit()
print(f"\nDone! Video saved as {OUTPUT_FILENAME}")