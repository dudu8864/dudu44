from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import math

app = Ursina()

# ==============================================================================
# 튜닝 가능한 물리 상수들
# (이전 코드와 동일하게 유지)
# ==============================================================================
PLAYER_BASE_SPEED = 8.0
GRAVITY_STRENGTH_OF_BALL = 40.0
MIN_PULL_DISTANCE_SQUARED = 2.0 * 2.0
PLAYER_DAMPING_FACTOR = 0.92
PLAYER_FLOOR_Y = 1.0
VELOCITY_THRESHOLD = 0.1

# ==============================================================================
# 전역 변수 초기화
# ==============================================================================
player_current_velocity = Vec3(0, 0, 0)
player_last_frame_position = Vec3(0, 0, 0)

# ===== 마우스 상호작용 관련 변수 =====
# 현재 마우스로 집고 있는 엔티티 (없으면 None)
picked_entity = None
# 집은 엔티티를 끌어올릴 목표 Y 높이
pick_up_height = 5.0
# 집은 엔티티를 끌어당길/밀어낼 목표 거리
pick_up_distance = 5.0

# ==============================================================================
# 엔티티 설정
# ==============================================================================
EditorCamera()

player = FirstPersonController(
    position=(0, PLAYER_FLOOR_Y + 1.0, 0),
    collider='box',
    speed=PLAYER_BASE_SPEED
)
player_last_frame_position.x = player.x
player_last_frame_position.y = player.y
player_last_frame_position.z = player.z

floor = Entity(model='plane', scale=(100, 1, 100), texture='grass', collider='box')

# 공 엔티티 (클릭 대상)
ball = Entity(model='sphere', color=color.red, position=(20, PLAYER_FLOOR_Y, 20), scale=1, collider='sphere')


# ==============================================================================
# input 함수 정의 (마우스 클릭 이벤트 처리)
# ==============================================================================
def input(key):
    global picked_entity

    if key == 'left mouse down': # 마우스 왼쪽 버튼을 눌렀을 때
        if mouse.hovered_entity == ball: # 클릭된 엔티티가 'ball'이라면
            picked_entity = ball # ball을 집음
            print(f"Ball picked! Current position: {ball.position}")
        else:
            picked_entity = None # 다른 것을 클릭했거나 아무것도 클릭하지 않았으면 해제
            print("Nothing or other entity picked.")

    if key == 'left mouse up': # 마우스 왼쪽 버튼을 뗐을 때
        if picked_entity == ball:
            picked_entity = None # 공 집는 것을 해제
            print("Ball released!")

    # 키보드 'e'를 눌러 집은 공을 던지는 기능 (선택 사항)
    if key == 'e' and picked_entity == ball:
        if camera.world_direction.length_squared() > 0: # 카메라 방향이 유효한지 확인
            throw_direction = camera.world_direction.normalized() # 카메라가 바라보는 방향
            throw_force = 50.0 # 던지는 힘 (조정 가능)
            
            # 던질 때 공에 속도를 직접 부여합니다.
            # 이전에 ball_velocity가 없었으므로 새로 정의 (만약 ball_velocity가 update에 있다면 그것 사용)
            # 여기서는 편의상 임시 속도를 부여합니다.
            ball.x += throw_direction.x * throw_force * time.dt # 즉시 위치 변경 (던지는 느낌)
            ball.y += throw_direction.y * throw_force * time.dt
            ball.z += throw_direction.z * throw_force * time.dt
            
            # 만약 공도 물리 계산을 한다면 여기에 ball_velocity += ... 식으로 적용
            # 현재는 공이 고정되어 있으므로, 던지면 고정된 상태에서 이동합니다.
            
            picked_entity = None # 던진 후 해제
            print("Ball thrown!")


# ==============================================================================
# update 함수 정의 (매 프레임 실행)
# ==============================================================================
def update():
    global player_current_velocity, player_last_frame_position, picked_entity

    # 1. FirstPersonController의 WASD 이동량 계산 및 player_current_velocity에 합산
    current_fpc_position = Vec3(player.x, player.y, player.z)
    fpc_move_this_frame = current_fpc_position - player_last_frame_position
    fpc_move_this_frame.y = 0 
    
    if fpc_move_this_frame.length_squared() > 0.001:
         player_current_velocity += fpc_move_this_frame / time.dt
    
    player_last_frame_position.x = player.x
    player_last_frame_position.y = player.y
    player_last_frame_position.z = player.z

    # 2. 공의 인력 계산 및 player_current_velocity에 합산 (공이 집혀 있지 않을 때만)
    if not picked_entity: # 공이 집혀 있지 않을 때만 인력 적용
        pull_vector_to_ball = Vec3(ball.x - player.x, 0, ball.z - player.z)
        distance_sq_to_ball_xz = pull_vector_to_ball.length_squared()

        if distance_sq_to_ball_xz < MIN_PULL_DISTANCE_SQUARED:
            effective_distance_sq = MIN_PULL_DISTANCE_SQUARED
        else:
            effective_distance_sq = distance_sq_to_ball_xz

        pull_force_magnitude = GRAVITY_STRENGTH_OF_BALL / effective_distance_sq

        if effective_distance_sq > 0.001:
            pull_direction_normalized = pull_vector_to_ball.normalized()
            player_current_velocity += pull_direction_normalized * pull_force_magnitude * time.dt
    
    # 3. 플레이어 속도에 감쇠(마찰) 적용
    player_current_velocity *= PLAYER_DAMPING_FACTOR

    if math.fabs(player_current_velocity.x) < VELOCITY_THRESHOLD: player_current_velocity.x = 0
    if math.fabs(player_current_velocity.z) < VELOCITY_THRESHOLD: player_current_velocity.z = 0
    if math.fabs(player_current_velocity.y) < VELOCITY_THRESHOLD: player_current_velocity.y = 0

    # 4. 플레이어 위치 업데이트
    player.x += player_current_velocity.x * time.dt
    player.z += player_current_velocity.z * time.dt
    
    # 5. 플레이어 바닥 고정
    if player.y < PLAYER_FLOOR_Y:
        player.y = PLAYER_FLOOR_Y
        player_current_velocity.y = 0

    # ===== 마우스로 집은 엔티티 조작 =====
    if picked_entity == ball: # 공을 마우스로 집고 있을 때
        # 카메라가 바라보는 방향으로 공을 일정 거리 앞에 고정합니다.
        # 즉, 플레이어가 공을 들고 있는 것처럼 보이게 합니다.
        target_pos = player.world_position + camera.world_direction * pick_up_distance
        
        # 공의 Y 좌표는 항상 바닥보다 높게 유지 (들어올린 효과)
        target_pos.y = max(target_pos.y, PLAYER_FLOOR_Y + pick_up_height)

        # 공의 위치를 목표 위치로 부드럽게 이동시킵니다.
        # Lerp (선형 보간)를 사용하면 부드러운 움직임이 가능합니다.
        picked_entity.x = lerp(picked_entity.x, target_pos.x, time.dt * 10) # 10은 부드러움 정도 (조정)
        picked_entity.y = lerp(picked_entity.y, target_pos.y, time.dt * 10)
        picked_entity.z = lerp(picked_entity.z, target_pos.z, time.dt * 10)
        
        # 공이 집혔을 때는 인력이 작동하지 않도록 `if not picked_entity:` 조건문으로 막아두었습니다.


app.run()