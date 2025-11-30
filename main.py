import numpy as np
import matplotlib.pyplot as plt
from typing import Callable, Tuple, List

np.random.seed(42)
# Hàm mục tiêu Schaffer N.2
def schaffer_n2(x: np.ndarray) -> float:
    """Hàm Schaffer N.2"""
    sum_sq = np.sum(x**2)
    numerator = np.sin(np.sqrt(sum_sq))**2 - 0.5
    denominator = (1 + 0.001 * sum_sq)**2
    return 0.5 + numerator / denominator

# Thông số cấu hình
class Config:
    SN = 40  # Kích thước quần thể
    MAX_CYCLE = 5000  # Số vòng lặp tối đa
    LIMIT = 30  # Giới hạn bỏ đói
    DIM = 5  # Số chiều
    LB = -10  # Cận dưới
    UB = 10  # Cận trên

# ============= ABC NGUYÊN BẢN =============
class ABC:
    def __init__(self, func: Callable, config: Config):
        self.func = func
        self.config = config
        self.population = None
        self.fitness = None
        self.trial = None
        self.best_solution = None
        self.best_fitness = float('inf')
        self.convergence = []
        
    def initialize_population(self):
        """Khởi tạo quần thể ngẫu nhiên"""
        self.population = np.random.uniform(
            self.config.LB, self.config.UB, 
            (self.config.SN, self.config.DIM)
        )
        self.fitness = np.array([self.func(ind) for ind in self.population])
        self.trial = np.zeros(self.config.SN)
        
        # Tìm nghiệm tốt nhất ban đầu
        best_idx = np.argmin(self.fitness)
        self.best_fitness = self.fitness[best_idx]
        self.best_solution = self.population[best_idx].copy()
    
    def employed_bee_phase(self):
        """Pha ong thợ"""
        for i in range(self.config.SN):
            # Chọn ngẫu nhiên một chiều
            j = np.random.randint(self.config.DIM)
            # Chọn ngẫu nhiên một ong khác
            k = np.random.randint(self.config.SN)
            while k == i:
                k = np.random.randint(self.config.SN)
            
            # Tạo nghiệm mới
            phi = np.random.uniform(-1, 1)
            v = self.population[i].copy()
            v[j] = self.population[i][j] + phi * (self.population[i][j] - self.population[k][j])
            v[j] = np.clip(v[j], self.config.LB, self.config.UB)
            
            # Đánh giá nghiệm mới
            v_fitness = self.func(v)
            
            # Lựa chọn tham lam
            if v_fitness < self.fitness[i]:
                self.population[i] = v
                self.fitness[i] = v_fitness
                self.trial[i] = 0
            else:
                self.trial[i] += 1
    
    def calculate_probabilities(self):
        """Tính xác suất chọn nguồn thức ăn"""
        fitness_values = 1.0 / (1.0 + self.fitness)
        return fitness_values / np.sum(fitness_values)
    
    def onlooker_bee_phase(self):
        """Pha ong quan sát"""
        probabilities = self.calculate_probabilities()
        
        for _ in range(self.config.SN):
            # Chọn nguồn thức ăn theo xác suất
            i = np.random.choice(self.config.SN, p=probabilities)
            
            # Chọn ngẫu nhiên một chiều
            j = np.random.randint(self.config.DIM)
            # Chọn ngẫu nhiên một ong khác
            k = np.random.randint(self.config.SN)
            while k == i:
                k = np.random.randint(self.config.SN)
            
            # Tạo nghiệm mới
            phi = np.random.uniform(-1, 1)
            v = self.population[i].copy()
            v[j] = self.population[i][j] + phi * (self.population[i][j] - self.population[k][j])
            v[j] = np.clip(v[j], self.config.LB, self.config.UB)
            
            # Đánh giá nghiệm mới
            v_fitness = self.func(v)
            
            # Lựa chọn tham lam
            if v_fitness < self.fitness[i]:
                self.population[i] = v
                self.fitness[i] = v_fitness
                self.trial[i] = 0
            else:
                self.trial[i] += 1
    
    def scout_bee_phase(self):
        """Pha ong trinh sát"""
        max_trial_idx = np.argmax(self.trial)
        if self.trial[max_trial_idx] > self.config.LIMIT:
            self.population[max_trial_idx] = np.random.uniform(
                self.config.LB, self.config.UB, self.config.DIM
            )
            self.fitness[max_trial_idx] = self.func(self.population[max_trial_idx])
            self.trial[max_trial_idx] = 0
    
    def update_best_solution(self):
        """Cập nhật nghiệm tốt nhất"""
        best_idx = np.argmin(self.fitness)
        if self.fitness[best_idx] < self.best_fitness:
            self.best_fitness = self.fitness[best_idx]
            self.best_solution = self.population[best_idx].copy()
    
    def optimize(self):
        """Chạy thuật toán tối ưu"""
        self.initialize_population()
        
        for cycle in range(self.config.MAX_CYCLE):
            self.employed_bee_phase()
            self.onlooker_bee_phase()
            self.scout_bee_phase()
            self.update_best_solution()
            self.convergence.append(self.best_fitness)
        
        return self.best_solution, self.best_fitness

# ============= GABC =============
class GABC(ABC):
    """ABC định hướng nghiệm tốt nhất"""
    
    def employed_bee_phase(self):
        """Pha ong thợ với hướng dẫn nghiệm tốt nhất"""
        for i in range(self.config.SN):
            j = np.random.randint(self.config.DIM)
            k = np.random.randint(self.config.SN)
            while k == i:
                k = np.random.randint(self.config.SN)
            
            # Công thức GABC
            phi = np.random.uniform(-1, 1)
            psi = np.random.uniform(-1, 1)
            v = self.population[i].copy()
            v[j] = (self.population[i][j] + 
                   phi * (self.population[i][j] - self.population[k][j]) +
                   psi * (self.best_solution[j] - self.population[i][j]))
            v[j] = np.clip(v[j], self.config.LB, self.config.UB)
            
            v_fitness = self.func(v)
            
            if v_fitness < self.fitness[i]:
                self.population[i] = v
                self.fitness[i] = v_fitness
                self.trial[i] = 0
            else:
                self.trial[i] += 1
    
    def onlooker_bee_phase(self):
        """Pha ong quan sát với hướng dẫn nghiệm tốt nhất"""
        probabilities = self.calculate_probabilities()
        
        for _ in range(self.config.SN):
            i = np.random.choice(self.config.SN, p=probabilities)
            j = np.random.randint(self.config.DIM)
            k = np.random.randint(self.config.SN)
            while k == i:
                k = np.random.randint(self.config.SN)
            
            phi = np.random.uniform(-1, 1)
            psi = np.random.uniform(-1, 1)
            v = self.population[i].copy()
            v[j] = (self.population[i][j] + 
                   phi * (self.population[i][j] - self.population[k][j]) +
                   psi * (self.best_solution[j] - self.population[i][j]))
            v[j] = np.clip(v[j], self.config.LB, self.config.UB)
            
            v_fitness = self.func(v)
            
            if v_fitness < self.fitness[i]:
                self.population[i] = v
                self.fitness[i] = v_fitness
                self.trial[i] = 0
            else:
                self.trial[i] += 1

# ============= IABC =============
class IABC(ABC):
    """ABC cải tiến theo hướng trọng trường"""
    
    def initialize_population(self):
        super().initialize_population()
        self.SF = np.ones(self.config.SN)  # Hệ số tìm kiếm
        self.prev_population = self.population.copy()
    
    def calculate_search_factor(self, i: int):
        """Tính hệ số tìm kiếm thích nghi"""
        # Vector từ vị trí trước đến vị trí hiện tại
        vec1 = self.population[i] - self.prev_population[i]
        # Vector từ vị trí hiện tại đến nghiệm tốt nhất
        vec2 = self.best_solution - self.population[i]
        
        # Tính cos(phi)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 > 1e-10 and norm2 > 1e-10:
            cos_phi = np.dot(vec1, vec2) / (norm1 * norm2)
        else:
            cos_phi = 0
        
        # Cập nhật SF
        if cos_phi > 0:
            self.SF[i] = self.SF[i] * (1 + cos_phi)
        else:
            self.SF[i] = self.SF[i] / (2 - cos_phi)
    
    def employed_bee_phase(self):
        """Pha ong thợ với hệ số tìm kiếm thích nghi"""
        self.prev_population = self.population.copy()
        
        for i in range(self.config.SN):
            j = np.random.randint(self.config.DIM)
            k = np.random.randint(self.config.SN)
            while k == i:
                k = np.random.randint(self.config.SN)
            
            # Công thức IABC
            phi = np.random.uniform(-1, 1)
            v = self.population[i].copy()
            v[j] = self.population[i][j] + self.SF[i] * phi * (self.population[i][j] - self.population[k][j])
            v[j] = np.clip(v[j], self.config.LB, self.config.UB)
            
            v_fitness = self.func(v)
            
            if v_fitness < self.fitness[i]:
                self.population[i] = v
                self.fitness[i] = v_fitness
                self.trial[i] = 0
            else:
                self.trial[i] += 1
            
            # Cập nhật hệ số tìm kiếm
            self.calculate_search_factor(i)

# ============= qABC =============
class qABC(ABC):
    """Quick ABC - ABC với tìm kiếm cục bộ nhanh"""
    
    def local_search(self, solution: np.ndarray) -> np.ndarray:
        """Tìm kiếm cục bộ xung quanh nghiệm"""
        best_local = solution.copy()
        best_fitness = self.func(best_local)
        
        for _ in range(3):  # Số bước tìm kiếm cục bộ
            j = np.random.randint(self.config.DIM)
            delta = np.random.uniform(-0.5, 0.5)
            candidate = best_local.copy()
            candidate[j] += delta
            candidate[j] = np.clip(candidate[j], self.config.LB, self.config.UB)
            
            candidate_fitness = self.func(candidate)
            if candidate_fitness < best_fitness:
                best_local = candidate
                best_fitness = candidate_fitness
        
        return best_local
    
    def employed_bee_phase(self):
        """Pha ong thợ với tìm kiếm cục bộ"""
        super().employed_bee_phase()
        
        # Áp dụng tìm kiếm cục bộ cho nghiệm tốt nhất
        best_idx = np.argmin(self.fitness)
        improved_solution = self.local_search(self.population[best_idx])
        improved_fitness = self.func(improved_solution)
        
        if improved_fitness < self.fitness[best_idx]:
            self.population[best_idx] = improved_solution
            self.fitness[best_idx] = improved_fitness

# ============= ABC-SA =============
class ABC_SA(ABC):
    """ABC kết hợp Simulated Annealing"""
    
    def __init__(self, func: Callable, config: Config):
        super().__init__(func, config)
        self.initial_temp = 100.0
        self.cooling_rate = 0.95
        self.temperature = self.initial_temp
    
    def acceptance_probability(self, old_fitness: float, new_fitness: float) -> float:
        """Tính xác suất chấp nhận nghiệm xấu hơn (SA)"""
        if new_fitness < old_fitness:
            return 1.0
        return np.exp(-(new_fitness - old_fitness) / self.temperature)
    
    def employed_bee_phase(self):
        """Pha ong thợ với SA"""
        for i in range(self.config.SN):
            j = np.random.randint(self.config.DIM)
            k = np.random.randint(self.config.SN)
            while k == i:
                k = np.random.randint(self.config.SN)
            
            phi = np.random.uniform(-1, 1)
            v = self.population[i].copy()
            v[j] = self.population[i][j] + phi * (self.population[i][j] - self.population[k][j])
            v[j] = np.clip(v[j], self.config.LB, self.config.UB)
            
            v_fitness = self.func(v)
            
            # Sử dụng SA để quyết định chấp nhận
            if np.random.random() < self.acceptance_probability(self.fitness[i], v_fitness):
                self.population[i] = v
                self.fitness[i] = v_fitness
                self.trial[i] = 0
            else:
                self.trial[i] += 1
    
    def optimize(self):
        """Chạy thuật toán với làm nguội nhiệt độ"""
        self.initialize_population()
        
        for cycle in range(self.config.MAX_CYCLE):
            self.employed_bee_phase()
            self.onlooker_bee_phase()
            self.scout_bee_phase()
            self.update_best_solution()
            self.convergence.append(self.best_fitness)
            
            # Làm nguội nhiệt độ
            self.temperature *= self.cooling_rate
        
        return self.best_solution, self.best_fitness

# ============= CHẠY THÍ NGHIỆM =============
def run_experiments():
    config = Config()
    algorithms = {
        'ABC': ABC,
        'GABC': GABC,
        'IABC': IABC,
        'qABC': qABC,
        'ABC-SA': ABC_SA
    }
    
    results = {}
    
    print("=" * 60)
    print("KẾT QUẢ THỰC NGHIỆM CÁC BIẾN THỂ ABC")
    print("=" * 60)
    print(f"Hàm mục tiêu: Schaffer N.2")
    print(f"Số chiều: {config.DIM}")
    print(f"Kích thước quần thể: {config.SN}")
    print(f"Số vòng lặp: {config.MAX_CYCLE}")
    print("=" * 60)
    
    for name, AlgorithmClass in algorithms.items():
        print(f"\nChạy {name}...", end=" ")
        algo = AlgorithmClass(schaffer_n2, config)
        best_sol, best_fit = algo.optimize()
        results[name] = {
            'solution': best_sol,
            'fitness': best_fit,
            'convergence': algo.convergence
        }
        print(f"Hoàn thành! Best fitness: {best_fit:.10f}")
    
    # Sắp xếp kết quả theo fitness
    print("\n" + "=" * 60)
    print("BẢNG XẾP HẠNG")
    print("=" * 60)
    sorted_results = sorted(results.items(), key=lambda x: x[1]['fitness'])
    
    for rank, (name, result) in enumerate(sorted_results, 1):
        print(f"{rank}. {name:10s}: {result['fitness']:.10f}")
    
    # Vẽ đồ thị hội tụ
    plt.figure(figsize=(12, 7))
    for name, result in results.items():
        plt.plot(result['convergence'], label=name, linewidth=2)
    
    plt.xlabel('Số vòng lặp', fontsize=12)
    plt.ylabel('Giá trị hàm mục tiêu', fontsize=12)
    plt.title('Đường cong hội tụ các biến thể ABC', fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.yscale('log')
    plt.tight_layout()
    plt.show()
    
    return results

# Chạy thí nghiệm
if __name__ == "__main__":
    results = run_experiments()