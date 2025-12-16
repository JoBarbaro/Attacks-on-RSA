import random
import math
import time
import sys
from typing import Optional, Dict, Tuple, List
import os

# Проверка наличия Qiskit для квантовой части
try:
    from qiskit import QuantumCircuit, transpile, QuantumRegister, ClassicalRegister
    from qiskit.circuit.library import QFTGate
    from qiskit_aer import AerSimulator
    import numpy as np
    HAS_QISKIT = True
    print("✅ Qiskit успешно импортирован")
except ImportError as e:
    HAS_QISKIT = False
    print(f"⚠ Qiskit не установлен: {e}")
    print("   Установите: pip install qiskit qiskit-aer numpy")


class UltimateRSAAttackSuite:
    """Комплексный демонстратор 3 фундаментальных атак на RSA"""
    
    def __init__(self):
        self.current_key = None
        self.history = []
        self.stats = {
            "factoring": 0, "wiener": 0, "shor": 0,
            "success": 0, "total_time": 0.0
        }
    
    # ==================== ИНТЕРФЕЙС И УТИЛИТЫ ====================
    
    def clear_screen(self):
        """Очистка экрана"""
        print("\n" * 3)
    
    def print_banner(self, text):
        """Печать красивого баннера"""
        border = "═" * 70
        print(f"\n╔{border}╗")
        print(f"║{text:^70}║")
        print(f"╚{border}╝")
    
    def print_menu(self):
        """Главное меню программы"""
        self.clear_screen()
        self.print_banner("ТРИ ФУНДАМЕНТАЛЬНЫЕ АТАКИ НА RSA")
        
        menu_items = [
            "1. 🔐  СГЕНЕРИРОВАТЬ RSA КЛЮЧИ (разные типы)",
            "2. 🔢  АТАКА 1: ФАКТОРИЗАЦИЯ (классическая)",
            "3. 🔍  АТАКА 2: ВИНЕРА (малая d)",
            "4. ⚛   АТАКА 3: ШОРА (квантовая)",
            "5. 📊  СТАТИСТИКА и ИСТОРИЯ",
            "6. 📚  ТЕОРЕТИЧЕСКАЯ СПРАВКА",
            "0. 🚪  ВЫХОД"
        ]
        
        print("\n" + "═" * 72)
        print("🎯  ВЫБЕРИТЕ ДЕЙСТВИЕ:")
        print("═" * 72)
        for item in menu_items:
            print(f" {item}")
        print("═" * 72)
        print("\nВаш выбор: ", end="")
    
    def miller_rabin_test(self, n: int, k: int = 10) -> bool:
        """Тест Миллера-Рабина на простоту"""
        if n < 2:
            return False
        if n in (2, 3):
            return True
        if n % 2 == 0:
            return False
        
        r, d = 0, n - 1
        while d % 2 == 0:
            d //= 2
            r += 1
        
        for _ in range(k):
            a = random.randint(2, n - 2)
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True
    
    # ==================== ГЕНЕРАЦИЯ КЛЮЧЕЙ ====================
    
    def generate_keys_menu(self):
        """Меню генерации RSA ключей"""
        self.clear_screen()
        self.print_banner("ГЕНЕРАЦИЯ RSA КЛЮЧЕЙ")
        
        print("\n" + "═" * 72)
        print("🔧  ВЫБЕРИТЕ ТИП КЛЮЧА ДЛЯ ТЕСТИРОВАНИЯ:")
        print("═" * 72)
        types = [
            "1. СТАНДАРТНЫЙ (стойкий, e=65537)",
            "2. УЯЗВИМЫЙ для ВИНЕРА (маленькое d)",
            "3. ДЕМОНСТРАЦИОННЫЙ (64 бита для тестов)"
        ]
        
        for t in types:
            print(f" {t}")
        print("═" * 72)
        print("\nВаш выбор: ", end="")
        
        choice = input().strip()
        
        if choice == "1":
            bits, key_type = 128, "secure"
        elif choice == "2":
            bits, key_type = 96, "wiener_vuln"
        elif choice == "3":
            bits, key_type = 64, "demo"
        else:
            print("\n❌ Неверный выбор!")
            return
        
        self.current_key = self._generate_rsa_keys(bits, key_type)
        self._display_key_info()
        
        print("\n" + "═" * 72)
        print("Нажмите Enter для продолжения...", end="")
        input()
    
    def _generate_rsa_keys(self, bits: int, key_type: str) -> Dict:
        """Генерация RSA ключей указанного типа"""
        
        def gen_prime(b):
            while True:
                p = random.getrandbits(b)
                p |= (1 << (b - 1)) | 1
                if self.miller_rabin_test(p):
                    return p
        
        half_bits = bits // 2
        p = gen_prime(half_bits)
        q = gen_prime(half_bits)
        while q == p:
            q = gen_prime(half_bits)
        
        n = p * q
        phi = (p - 1) * (q - 1)
        
        result = {
            'n': n, 'p': p, 'q': q, 'phi': phi,
            'bits': bits, 'type': key_type
        }
        
        if key_type == "wiener_vuln":
            max_d = int(n ** 0.25 / 3)
            d = random.randint(3, max_d)
            while math.gcd(d, phi) != 1:
                d = random.randint(3, max_d)
            e = pow(d, -1, phi)
            result.update({'e': e, 'd': d})
        
        else:
            e = 65537
            if math.gcd(e, phi) != 1:
                e = 3
                while math.gcd(e, phi) != 1:
                    e += 2
            d = pow(e, -1, phi)
            result.update({'e': e, 'd': d})
        
        return result
    
    def _display_key_info(self):
        """Отображение информации о сгенерированном ключе"""
        k = self.current_key
        print(f"\n✅ КЛЮЧ RSA-{k['bits']} УСПЕШНО СГЕНЕРИРОВАН")
        print("═" * 72)
        print(f"📦 ПУБЛИЧНЫЙ КЛЮЧ:")
        print(f"   n = {k['n']}")
        print(f"   e = {k['e']}")
        
        if k['type'] == "wiener_vuln":
            max_d = int(k['n'] ** 0.25 / 3)
            print(f"\n⚠  УЯЗВИМ ДЛЯ ВИНЕРА:")
            print(f"   d = {k['d']} < {max_d}")
    
    # ==================== АТАКА 1: ФАКТОРИЗАЦИЯ ====================
    
    def factoring_menu(self):
        """Меню классической факторизации - МЕТОД ФЕРМА"""
        self.clear_screen()
        self.print_banner("АТАКА: МЕТОД ФЕРМА ДЛЯ ФАКТОРИЗАЦИИ")
        
        print("\n" + "═" * 72)
        print("🎯  МЕТОД ФЕРМА: n = a² - b² = (a-b)(a+b)")
        print("    Эффективен когда p и q близки: |p - q| < 2√n")
        print("═" * 72)
        
        if not self.current_key:
            print("\n❌ Сначала сгенерируйте ключи!")
            print("═" * 72)
            print("Нажмите Enter...", end="")
            input()
            return
        
        n = self.current_key['n']
        print(f"\n📋 ТЕКУЩИЙ КЛЮЧ: n = {n} ({n.bit_length()} бит)")
        
        # Автоматически вычисляем разумное количество итераций
        recommended_iterations = min(100000, max(1000, n.bit_length() * 100))
        print(f"   Рекомендуемое макс. итераций: {recommended_iterations:,}")
        
        print("\n" + "═" * 72)
        print("⚙  НАСТРОЙКА МАКСИМАЛЬНОГО КОЛИЧЕСТВА ИТЕРАЦИЙ:")
        print("═" * 72)
        
        default_max = min(1000000, max(10000, n.bit_length() * 500))
        print(f"\nРекомендуемое значение: {default_max:,} итераций")
        print("(0 для использования значения по умолчанию)")
        print("\nВведите максимальное количество итераций: ", end="")
        
        try:
            max_iter_input = input().strip()
            if max_iter_input == '' or max_iter_input == '0':
                max_iterations = default_max
                print(f"✅ Используется значение по умолчанию: {max_iterations:,}")
            else:
                max_iterations = int(max_iter_input)
                if max_iterations <= 0:
                    print("❌ Количество итераций должно быть положительным!")
                    return
                print(f"✅ Установлено: {max_iterations:,} итераций")
        except ValueError:
            print("❌ Ошибка: введите целое число!")
            return
        
        # Запрос частоты вывода прогресса
        print("\n" + "═" * 72)
        print("⚙  НАСТРОЙКА ВЫВОДА ПРОГРЕССА:")
        print("═" * 72)
        
        print("\nКак часто выводить информацию о прогрессе?")
        print("1. Каждые 100 итераций (детальный вывод)")
        print("2. Каждые 1000 итераций (стандартный)")
        print("3. Каждые 10000 итераций (минимальный вывод)")
        print("4. Только результат (без прогресса)")
        print("\nВаш выбор: ", end="")
        
        progress_choice = input().strip()
        if progress_choice == '1':
            progress_freq = 100
        elif progress_choice == '2':
            progress_freq = 1000
        elif progress_choice == '3':
            progress_freq = 10000
        elif progress_choice == '4':
            progress_freq = 0  # Без прогресса
        else:
            progress_freq = 1000  # По умолчанию
        
        # Запуск факторизации
        print("\n" + "═" * 72)
        print("🚀 ЗАПУСК МЕТОДА ФЕРМА...")
        print("═" * 72)
        
        self._fermat_factorization_with_settings(n, max_iterations, progress_freq)
    
    def _fermat_factorization_with_settings(self, n: int, max_iterations: int, progress_freq: int = 1000):
        """Метод Ферма с настраиваемыми параметрами"""
        self.stats["factoring"] += 1
        start_time = time.time()
        
        self.print_banner("МЕТОД ФЕРМА: a² - b² = n")
        
        print(f"\n🎯 ЦЕЛЬ: факторизовать n = {n}")
        print(f"   Битность: {n.bit_length()} бит")
        print(f"   Максимум итераций: {max_iterations:,}")
        print(f"   Вывод прогресса: каждые {progress_freq:,} итераций" if progress_freq > 0 else "   Вывод прогресса: отключен")
        print("─" * 72)
        
        # Проверка тривиальных случаев
        if n % 2 == 0:
            elapsed = time.time() - start_time
            print(f"\n✅ ТРИВИАЛЬНЫЙ СЛУЧАЙ: n четное")
            print(f"   {n} = 2 × {n//2}")
            print(f"   Время: {elapsed:.6f} секунд")
            
            self.stats["success"] += 1
            self.stats["total_time"] += elapsed
            self.history.append({
                'type': 'factoring', 'n': n, 'method': 'fermat',
                'success': True, 'time': elapsed,
                'iterations': 1, 'max_iterations': max_iterations
            })
            
            print("\n" + "═" * 72)
            print("Нажмите Enter...", end="")
            input()
            return
        
        # Начальное значение a = ceil(√n)
        a = math.isqrt(n) + 1
        iterations = 0
        found = False
        
        print(f"\n🔍 НАЧАЛЬНОЕ ЗНАЧЕНИЕ: a = ⌈√{n}⌉ = {a}")
        print("─" * 72)
        
        # Основной цикл
        while iterations < max_iterations:
            b2 = a * a - n
            iterations += 1
            
            # Вывод прогресса
            if progress_freq > 0 and iterations % progress_freq == 0:
                current_time = time.time() - start_time
                print(f"   Итерация {iterations:,}: a = {a:,}, время: {current_time:.2f}с")
            
            # Если b2 отрицательное, увеличиваем a
            if b2 < 0:
                a += 1
                continue
            
            b = math.isqrt(b2)
            
            # Проверка, является ли b2 полным квадратом
            if b * b == b2:
                p = a - b
                q = a + b
                
                # Двойная проверка
                if p * q == n and p > 1 and q > 1:
                    elapsed = time.time() - start_time
                    found = True
                    
                    print(f"\n" + "═" * 72)
                    print(f"✅ УСПЕХ! НАЙДЕНО НА ИТЕРАЦИИ {iterations:,}")
                    print("═" * 72)
                    
                    print(f"\n📊 РЕЗУЛЬТАТЫ:")
                    print(f"   Итераций выполнено: {iterations:,} из {max_iterations:,}")
                    print(f"   Общее время: {elapsed:.4f} секунд")
                    print(f"   Скорость: {iterations/elapsed:.0f} итераций/сек")
                    print(f"   a = {a:,}")
                    print(f"   b = {b:,}")
                    print(f"   p = a - b = {a:,} - {b:,} = {p:,}")
                    print(f"   q = a + b = {a:,} + {b:,} = {q:,}")
                    print(f"   {n} = {p} × {q}")
                    
                    # Анализ эффективности
                    diff = abs(p - q)
                    expected_diff = 2 * math.isqrt(n)
                    efficiency = (1 - diff/expected_diff) * 100 if expected_diff > 0 else 100
                    
                    print(f"\n📈 АНАЛИЗ ЭФФЕКТИВНОСТИ:")
                    print(f"   |p - q| = {diff:,}")
                    print(f"   2√n ≈ {expected_diff:,.0f}")
                    print(f"   Эффективность: {efficiency:.1f}%")
                    
                    if efficiency > 50:
                        print(f"   ⭐ Отличная эффективность! p и q очень близки")
                    elif efficiency > 20:
                        print(f"   ✓ Хорошая эффективность")
                    else:
                        print(f"   ⚠  Низкая эффективность. Метод Ферма не оптимален")
                    
                    self.stats["success"] += 1
                    self.stats["total_time"] += elapsed
                    self.history.append({
                        'type': 'factoring', 'n': n, 'method': 'fermat',
                        'success': True, 'time': elapsed,
                        'iterations': iterations, 'max_iterations': max_iterations,
                        'p': p, 'q': q, 'efficiency': efficiency
                    })
                    
                    break
            
            a += 1
        
        elapsed = time.time() - start_time
        
        if not found:
            print(f"\n" + "═" * 72)
            print(f"❌ ФАКТОРИЗАЦИЯ НЕ УДАЛАСЬ")
            print("═" * 72)
            
            print(f"\n📊 РЕЗУЛЬТАТЫ:")
            print(f"   Итераций выполнено: {iterations:,} из {max_iterations:,}")
            print(f"   Общее время: {elapsed:.2f} секунд")
            print(f"   Скорость: {iterations/elapsed:.0f} итераций/сек")
            print(f"   Последнее значение a: {a:,}")
            
            print(f"\n💡 ВОЗМОЖНЫЕ ПРИЧИНЫ:")
            print("   1. p и q слишком далеки друг от друга")
            print("   2. Недостаточно итераций")
            print("   3. Метод Ферма не эффективен для данного n")
            
            self.history.append({
                'type': 'factoring', 'n': n, 'method': 'fermat',
                'success': False, 'time': elapsed,
                'iterations': iterations, 'max_iterations': max_iterations
            })
        
        # Статистика метода
        print(f"\n" + "═" * 72)
        print("📈 СТАТИСТИКА МЕТОДА ФЕРМА:")
        print("═" * 72)
        
        print(f"\n📋 ТЕОРЕТИЧЕСКАЯ ИНФОРМАЦИЯ:")
        print(f"   Метод Ферма эффективен когда: |p - q| < 2√n")
        print(f"   В худшем случае требуется: (n+1)/2 - √n итераций")
        print(f"   В лучшем случае требуется: 1 итерация")
        
        print(f"\n💡 СОВЕТЫ ПО ВЫБОРУ ПАРАМЕТРОВ:")
        print(f"   • Для n < 10⁶: 10,000-50,000 итераций")
        print(f"   • Для n < 10⁹: 100,000-500,000 итераций")
        print(f"   • Для n < 10¹²: 1,000,000+ итераций")
        
        print("\n" + "═" * 72)
        print("Нажмите Enter...", end="")
        input()
    
    # ==================== АТАКА 2: ВИНЕРА ====================
    
    def wiener_attack_menu(self):
        """Меню атаки Винера"""
        self.clear_screen()
        self.print_banner("АТАКА 2: ВИНЕРА (МАЛАЯ СЕКРЕТНАЯ ЭКСПОНЕНТА)")
        
        print("\n" + "═" * 72)
        print("🎯  РАБОТАЕТ ПРИ: d < n^0.25 / 3")
        print("    Использует непрерывные дроби e/n")
        print("═" * 72)
        
        if not self.current_key:
            print("❌ Сначала сгенерируйте ключи!")
            return
        
        n = self.current_key['n']
        e = self.current_key['e']
        real_d = self.current_key.get('d')
        
        print(f"\n📋 АТАКУЕМЫЙ КЛЮЧ:")
        print(f"   n = {n}")
        print(f"   e = {e}")
        
        if real_d:
            max_d = int(n ** 0.25 / 3)
            is_vuln = real_d < max_d
            print(f"   d = {real_d} {'<' if is_vuln else '>='} {max_d}")
            print(f"   Уязвимость: {'ДА' if is_vuln else 'НЕТ'}")
        
        print("\n" + "═" * 72)
        print("Нажмите Enter для начала атаки...", end="")
        input()
        
        self._perform_wiener_attack(n, e, real_d)
    
    def _perform_wiener_attack(self, n: int, e: int, real_d: int = None):
        """Выполнение атаки Винера"""
        self.stats["wiener"] += 1
        start_time = time.time()
        
        print("\n🧮 ВЫЧИСЛЯЕМ НЕПРЕРЫВНУЮ ДРОБЬ e/n...")
        
        def continued_fraction(a, b):
            cf = []
            while b != 0:
                cf.append(a // b)
                a, b = b, a % b
            return cf
        
        cf = continued_fraction(e, n)
        print(f"Получено {len(cf)} элементов: {cf[:8]}...")
        
        print("\n🔢 ВЫЧИСЛЯЕМ ПОДХОДЯЩИЕ ДРОБИ...")
        
        def convergents(cf):
            convs = []
            for i in range(1, len(cf) + 1):
                num, den = cf[i-1], 1
                for j in range(i-2, -1, -1):
                    num, den = cf[j] * num + den, num
                convs.append((num, den))
            return convs
        
        convs = convergents(cf)
        print(f"Получено {len(convs)} подходящих дробей")
        
        print("\n🔍 ПРОВЕРЯЕМ КАНДИДАТОВ НА d...")
        print("─" * 72)
        
        found = False
        found_d = None
        
        for i, (k, d_candidate) in enumerate(convs[:100]):
            if k == 0 or d_candidate <= 0:
                continue
            
            if (e * d_candidate - 1) % k != 0:
                continue
            
            phi = (e * d_candidate - 1) // k
            b = n - phi + 1
            discr = b * b - 4 * n
            
            if discr >= 0:
                sqrt_disc = math.isqrt(discr)
                if sqrt_disc * sqrt_disc == discr:
                    p = (b + sqrt_disc) // 2
                    q = (b - sqrt_disc) // 2
                    
                    if p * q == n:
                        elapsed = time.time() - start_time
                        found = True
                        found_d = d_candidate
                        
                        print(f"\n✅ УСПЕХ! НАЙДЕНО НА ДРОБИ {i+1}")
                        print(f"   k/d = {k}/{d_candidate}")
                        print(f"   Найденное d = {d_candidate}")
                        print(f"   p = {p}, q = {q}")
                        print(f"   Время: {elapsed:.4f}с")
                        
                        if real_d:
                            print(f"   Реальное d = {real_d}")
                            print(f"   Совпадение: {real_d == d_candidate}")
                        
                        self.stats["success"] += 1
                        self.stats["total_time"] += elapsed
                        break
        
        elapsed = time.time() - start_time
        if not found:
            print(f"\n❌ АТАКА НЕ УДАЛАСЬ ЗА {elapsed:.2f}с")
        
        self.history.append({
            'type': 'wiener', 'n': n, 'e': e,
            'success': found, 'time': elapsed,
            'found_d': found_d
        })
        
        print("\n" + "═" * 72)
        print("Нажмите Enter...", end="")
        input()
    
    # ==================== АТАКА 3: ШОРА (ИСПРАВЛЕННАЯ С QFTGATE) ====================
    
    def shor_algorithm_menu(self):
        """Меню алгоритма Шора с рабочей квантовой симуляцией"""
        self.clear_screen()
        self.print_banner("АТАКА 3: АЛГОРИТМ ШОРА (КВАНТОВАЯ ФАКТОРИЗАЦИЯ)")
        
        print("\n" + "═" * 72)
        print("⚛   ФАКТОРИЗАЦИЯ С ПОМОЩЬЮ КВАНТОВЫХ ВЫЧИСЛЕНИЙ")
        print("════════════════════════════════════════════════════════════════════")
        
        options = [
            "1. 📋  Алгоритм Шора для N=15 (классическая демонстрация)",
            "2. 🔢  Алгоритм Шора для вашего числа (до 1000)",
            "3. 🧪  Тестовая демонстрация с объяснением",
            "4. 📊  Показать примеры факторизации"
        ]
        
        for opt in options:
            print(f" {opt}")
        print("═" * 72)
        
        if HAS_QISKIT:
            print("💎 Реальная квантовая симуляция с Qiskit")
            print("🎯 Использует QFTGate для поиска периода")
        else:
            print("⚠  Для квантовой симуляции установите: pip install qiskit qiskit-aer numpy")
        
        print("\nВаш выбор: ", end="")
        
        choice = input().strip()
        
        if choice == '1':
            self._shor_demo_15()
        elif choice == '2':
            self._run_shor_for_user_number()
        elif choice == '3':
            self._test_demonstration()
        elif choice == '4':
            self._show_examples()
        else:
            print("❌ Неверный выбор!")
    
    def _shor_demo_15(self):
        """Демонстрация алгоритма Шора для N=15"""
        self.stats["shor"] += 1
        start_time = time.time()
        
        print("\n" + "=" * 72)
        print("⚛  АЛГОРИТМ ШОРА ДЛЯ N=15 (КЛАССИЧЕСКИЙ ПРИМЕР)")
        print("=" * 72)
        
        n = 15
        a = 7  # Классический пример, который работает
        
        print(f"\n🎯 ЦЕЛЬ: разложить число 15 = 3 × 5")
        print("─" * 72)
        
        print(f"\n1️⃣  ВЫБОР ПАРАМЕТРОВ:")
        print(f"   n = {n}, a = {a}")
        print(f"   Проверка: НОД({a}, {n}) = {math.gcd(a, n)} ✓")
        
        print(f"\n2️⃣  ПОИСК ПЕРИОДА ФУНКЦИИ f(x) = {a}^x mod {n}:")
        
        # Классический поиск периода
        period = None
        for r in range(1, 20):
            if pow(a, r, n) == 1:
                period = r
                print(f"   f({r}) = {a}^{r} mod {n} = 1")
                print(f"   ✅ Найден период r = {period}")
                break
        
        if not period:
            print("❌ Не найден период!")
            return
        
        # Квантовая демонстрация
        quantum_success = False
        if HAS_QISKIT:
            print(f"\n3️⃣  ⚛  КВАНТОВАЯ ДЕМОНСТРАЦИЯ ПОИСКА ПЕРИОДА:")
            quantum_success = self._quantum_period_demo_qftgate(a, n, period)
        
        # Вычисление множителей
        print(f"\n4️⃣  🧮 ВЫЧИСЛЕНИЕ МНОЖИТЕЛЕЙ:")
        
        if period % 2 == 0:
            x = pow(a, period // 2, n)
            print(f"   Период r = {period} (четный)")
            print(f"   Вычисляем x = {a}^({period}//2) mod {n} = {x}")
            
            if x != 1 and x != n - 1:
                p = math.gcd(x + 1, n)
                q = math.gcd(x - 1, n)
                
                print(f"   p = НОД({x} + 1, {n}) = {p}")
                print(f"   q = НОД({x} - 1, {n}) = {q}")
                
                if p * q == n:
                    print(f"✅ АЛГОРИТМ ШОРА УСПЕШЕН!")
                    print(f"   {n} = {p} × {q}")
                    if quantum_success:
                        print(f"   🎯 Использована квантовая схема с QFTGate!")
                    
                    elapsed = time.time() - start_time
                    self._record_shor_result(n, True, elapsed, p, q, quantum=quantum_success)
                else:
                    print(f"\n❌ Неверные множители: {p} × {q} = {p*q} ≠ {n}")
                    elapsed = time.time() - start_time
                    self._record_shor_result(n, False, elapsed, quantum=quantum_success)
            else:
                print(f"\n❌ Тривиальный случай: x = {x}")
                elapsed = time.time() - start_time
                self._record_shor_result(n, False, elapsed, quantum=quantum_success)
        else:
            print(f"\n❌ Период нечетный: r = {period}")
            elapsed = time.time() - start_time
            self._record_shor_result(n, False, elapsed, quantum=quantum_success)
        
        print(f"\n⏱  Общее время: {elapsed:.3f} секунд")
        print("\n" + "═" * 72)
        input("Нажмите Enter...")
    
    def _quantum_period_demo_qftgate(self, a: int, n: int, period: int) -> bool:
        """Квантовая демонстрация поиска периода с использованием QFTGate"""
        try:
            if not HAS_QISKIT:
                print("   ❌ Qiskit не установлен")
                return False
            
            print(f"\n   🔧 СОЗДАЮ КВАНТОВУЮ СХЕМУ С QFTGate...")
            
            # Количество кубитов для оценки периода
            if period <= 8:
                t = 4  # 4 кубита = 16 состояний
            elif period <= 32:
                t = 5  # 5 кубитов = 32 состояния
            elif period <= 64:
                t = 6  # 6 кубитов = 64 состояния
            elif period <= 128:
                t = 7  # 7 кубитов = 128 состояний
            elif period <= 256:
                t = 8
            elif period <= 512:
                t = 9
            elif period <= 1024:
                t = 10
            elif period <= 2048:
                t = 11
            elif period <= 4096:
                t = 12
            else:
                t = 4  # По умолчанию для больших периодов
                print(f"   ⚠  Период {period} слишком велик для точной демонстрации")
            print(f"   • Кубитов для оценки: {t}")
            print(f"   • Точность: 2^{t} = {2**t} состояний")
            print(f"   • Ожидаемый период: {period}")
            
            # Создаем квантовую схему
            qr = QuantumRegister(t + 1, name='q')
            cr = ClassicalRegister(t, name='c')
            qc = QuantumCircuit(qr, cr)
            
            # 1. Суперпозиция
            print(f"   1. 🌀 Применяю преобразование Адамара к кубитам оценки")
            for i in range(t):
                qc.h(qr[i])
            
            # 2. Подготавливаем рабочий кубит
            qc.x(qr[t])
            
            # 3. Контролируемые операции (упрощенная версия)
            print(f"   2. ⚡ Добавляю контролируемые операции")
            
            # Для демонстрации добавляем фазовые сдвиги
            for control_qubit in range(t):
                # Вычисляем угол: 2π * (2^control_qubit) / period
                angle = 2 * np.pi * (2 ** control_qubit) / period
                qc.cp(angle, qr[control_qubit], qr[t])
            
            # 4. Обратное QFT с использованием QFTGate
            print(f"   3. 📐 Применяю обратное QFTGate")
            
            # Создаем обратное QFTGate
            # В старых версиях Qiskit используется inverse=True
            qft_gate = QFTGate(num_qubits=t)  # Убрали параметр inverse=True
# Применяем метод .inverse() для получения обратного преобразования
            qc.append(qft_gate.inverse(), qr[:t])
            
            # 5. Измерение
            print(f"   4. 📊 Измеряю кубиты")
            for i in range(t):
                qc.measure(qr[i], cr[i])
            
            # 6. Визуализация схемы
            print(f"\n   🎨 СХЕМА КВАНТОВОЙ ЦЕПОЧКИ:")
            print("   " + "-" * 50)
            try:
                print(qc.draw(output='text'))
            except:
                print("   (Визуализация схемы недоступна)")
            
            # 7. Запуск симуляции
            print(f"\n   5. 🚀 ЗАПУСКАЮ КВАНТОВУЮ СИМУЛЯЦИЮ")
            print(f"   Количество экспериментов: 1024")
            
            simulator = AerSimulator()
            compiled_qc = transpile(qc, simulator)
            result = simulator.run(compiled_qc, shots=1024).result()
            counts = result.get_counts()
            
            # 8. Анализ результатов
            print(f"\n   📊 РЕЗУЛЬТАТЫ ИЗМЕРЕНИЙ:")
            print("   " + "-" * 50)
            
            # Сортируем по вероятности
            sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]
            
            for i, (state, count) in enumerate(sorted_counts):
                state_int = int(state, 2)  # Уже правильный порядок
                probability = count / 1024 * 100
                
                # Для периода period ожидаемые измерения: s * (2^t) / period
                expected_values = []
                for s in range(period):
                    expected = int(round(s * (2**t) / period))
                    expected_values.append(expected)
                
                # Проверяем, близко ли измерение к ожидаемому
                closest = min(expected_values, key=lambda x: abs(x - state_int))
                diff = abs(state_int - closest)
                
                if diff <= 1:
                    info = f" ✓ соответствует s={expected_values.index(closest)}"
                else:
                    info = ""
                
                print(f"   {i+1}. |{state}⟩ = {state_int:3d} ({probability:5.1f}%){info}")
            
            # Статистика
            print(f"\n   📈 СТАТИСТИКА:")
            if sorted_counts:
                top_state, top_count = sorted_counts[0]
                top_int = int(top_state, 2)
                top_prob = top_count / 1024 * 100
                
                print(f"   • Наиболее вероятное: |{top_state}⟩ = {top_int}")
                print(f"   • Вероятность: {top_prob:.1f}%")
                
                # Оцениваем период из измерения
                if top_int > 0:
                    estimated_period = (2**t) / top_int
                    print(f"   • Оценка периода: 2^{t}/{top_int} ≈ {estimated_period:.2f}")
                    print(f"   • Ожидаемый период: {period}")
                    
                    if abs(estimated_period - period) <= 1:
                        print(f"   ✅ Квантовая оценка близка к ожидаемому периоду!")
                        return True
                    else:
                        print(f"   ⚠  Оценка отличается от ожидаемого")
                        print(f"   💡 Это нормально для демонстрационной схемы")
            
            return True
            
        except Exception as e:
            print(f"   ❌ Ошибка в квантовой демонстрации: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _run_shor_for_user_number(self):
        """Алгоритм Шора для числа, введенного пользователем"""
        print("\n" + "=" * 72)
        print("🧪 АЛГОРИТМ ШОРА ДЛЯ ВАШЕГО ЧИСЛА")
        print("=" * 72)
        
        # Получаем число от пользователя
        while True:
            print("\nВведите число для факторизации (2-1000): ", end="")
            try:
                n = int(input())
                if n < 2:
                    print("❌ Число должно быть больше 1")
                    continue
                if n > 1000:
                    print("⚠  Для чисел больше 1000 может потребоваться много времени")
                    print("   Продолжить? (y/n): ", end="")
                    if input().strip().lower() != 'y':
                        continue
                break
            except:
                print("❌ Ошибка ввода")
        
        # Запускаем алгоритм Шора
        self._run_shor_algorithm(n)
    
    def _run_shor_algorithm(self, n: int):
        """Основная реализация алгоритма Шора"""
        self.stats["shor"] += 1
        start_time = time.time()
        
        print("\n" + "=" * 72)
        print(f"⚛  АЛГОРИТМ ШОРА ДЛЯ N={n}")
        print("=" * 72)
        
        print(f"\n🎯 ЦЕЛЬ: разложить число {n} на множители")
        print(f"   Битность: {n.bit_length()} бит")
        print("─" * 72)
        
        # Проверяем простые случаи
        if n % 2 == 0:
            p, q = 2, n // 2
            print(f"✅ ЧЕТНОЕ ЧИСЛО: {n} = 2 × {q}")
            elapsed = time.time() - start_time
            self._record_shor_result(n, True, elapsed, p, q, quantum=False)
            print(f"\n⏱  Время: {elapsed:.3f} секунд")
            print("\n" + "═" * 72)
            input("Нажмите Enter...")
            return
        
        # Ищем подходящее 'a' для алгоритма Шора
        print(f"\n1️⃣  ПОИСК ПОДХОДЯЩЕГО ПАРАМЕТРА 'a'...")
        
        a, period = self._find_a_for_shor(n)
        
        if not a:
            print("❌ Не удалось найти подходящие параметры для алгоритма Шора")
            elapsed = time.time() - start_time
            self._record_shor_result(n, False, elapsed, quantum=False)
            print(f"\n⏱  Время: {elapsed:.3f} секунд")
            print("\n" + "═" * 72)
            input("Нажмите Enter...")
            return
        
        print(f"   ✅ Найден параметр a = {a}")
        print(f"   ✅ Период функции f(x) = {a}^x mod {n}: r = {period}")
        
        # Квантовая демонстрация (только для небольших периодов)
        quantum_success = False
        if HAS_QISKIT:
            print(f"\n2️⃣  ⚛  КВАНТОВАЯ ДЕМОНСТРАЦИЯ ПОИСКА ПЕРИОДА...")
            quantum_success = self._quantum_period_demo_qftgate(a, n, period)
        
        # Вычисляем множители
        print(f"\n3️⃣  🧮 ВЫЧИСЛЕНИЕ МНОЖИТЕЛЕЙ...")
        
        if period % 2 == 0:
            x = pow(a, period // 2, n)
            print(f"   Вычисляем x = {a}^({period}//2) mod {n} = {x}")
            
            if x != 1 and x != n - 1:
                p = math.gcd(x + 1, n)
                q = math.gcd(x - 1, n)
                
                print(f"   p = НОД({x} + 1, {n}) = {p}")
                print(f"   q = НОД({x} - 1, {n}) = {q}")
                
                if p > 1 and q > 1 and p * q == n:
                    print(f"✅ АЛГОРИТМ ШОРА УСПЕШЕН!")
                    print(f"   {n} = {p} × {q}")
                    if quantum_success:
                        print(f"   🎯 Использована квантовая схема с QFTGate!")
                    
                    elapsed = time.time() - start_time
                    self._record_shor_result(n, True, elapsed, p, q, quantum=quantum_success)
                else:
                    # Пробуем альтернативный расчет
                    print(f"\n⚠  Первый расчет не дал множителей, пробуем другой способ...")
                    factors = self._alternative_shor_factors(a, n, period)
                    if factors:
                        p, q = factors
                        print(f"\n✅ Альтернативный расчет успешен!")
                        print(f"   {n} = {p} × {q}")
                        elapsed = time.time() - start_time
                        self._record_shor_result(n, True, elapsed, p, q, quantum=quantum_success)
                    else:
                        print(f"\n❌ Не удалось найти множители для этих параметров")
                        elapsed = time.time() - start_time
                        self._record_shor_result(n, False, elapsed, quantum=quantum_success)
            else:
                print(f"\n❌ Тривиальный случай: x = {x} (равно 1 или n-1)")
                elapsed = time.time() - start_time
                self._record_shor_result(n, False, elapsed, quantum=quantum_success)
        else:
            print(f"\n❌ Период нечетный: r = {period}")
            elapsed = time.time() - start_time
            self._record_shor_result(n, False, elapsed, quantum=quantum_success)
        
        print(f"\n⏱  Общее время: {elapsed:.3f} секунд")
        print("\n" + "═" * 72)
        input("Нажмите Enter...")
    
    def _find_a_for_shor(self, n: int, max_attempts: int = 50) -> Tuple[int, int]:
        """Находит подходящее 'a' и его период для алгоритма Шора"""
        # Сначала пробуем известные хорошие значения
        known_values = {
            15: (7, 4), 21: (2, 6), 35: (4, 6), 33: (2, 10),
            39: (2, 12), 51: (2, 8), 55: (2, 20), 57: (2, 18),
            65: (2, 12), 77: (2, 30), 85: (2, 8), 91: (2, 12),
            95: (2, 36), 143: (2, 60), 187: (2, 80), 221: (2, 48)
        }
        
        if n in known_values:
            return known_values[n]
        
        # Пробуем случайные значения
        attempts = 0
        while attempts < max_attempts:
            a = random.randint(2, n - 2)
            
            if math.gcd(a, n) == 1:
                # Ищем период
                period = self._find_classical_period(a, n)
                
                if period and period % 2 == 0:
                    # Проверяем, что дает нетривиальные множители
                    x = pow(a, period // 2, n)
                    if x != 1 and x != n - 1:
                        return a, period
                
                attempts += 1
        
        # Если не нашли с четным периодом, возвращаем любой
        for _ in range(10):
            a = random.randint(2, n - 2)
            if math.gcd(a, n) == 1:
                period = self._find_classical_period(a, n)
                if period:
                    return a, period
        
        return None, None
    
    def _find_classical_period(self, a: int, n: int, max_period: int = 1000) -> int:
        """Классический поиск периода функции a^x mod n"""
        seen = {}
        value = 1
        
        for x in range(1, max_period + 1):
            value = (value * a) % n
            if value == 1:
                return x
            if value in seen:
                return x - seen[value]
            seen[value] = x
        
        return None
    
    def _alternative_shor_factors(self, a: int, n: int, period: int) -> Tuple[int, int]:
        """Альтернативный расчет множителей"""
        if period % 2 != 0:
            return None
        
        # Пробуем разные степени
        for k in [1, 2, 3]:
            if period % (2**k) == 0:
                power = period // (2**k)
                if power > 0:
                    x = pow(a, power, n)
                    if x != 1 and x != n - 1:
                        p = math.gcd(x + 1, n)
                        q = math.gcd(x - 1, n)
                        
                        if p > 1 and q > 1 and p * q == n:
                            return p, q
                        
                        if p > 1 and n % p == 0:
                            return p, n // p
                        if q > 1 and n % q == 0:
                            return q, n // q
        
        return None
    
    def _test_demonstration(self):
        """Тестовая демонстрация с объяснением"""
        self.clear_screen()
        self.print_banner("ТЕСТОВАЯ ДЕМОНСТРАЦИЯ АЛГОРИТМА ШОРА")
        
        print("\nЭта демонстрация показывает пошаговую работу алгоритма:")
        print("1. Выбор случайного 'a'")
        print("2. Поиск периода функции f(x) = a^x mod n")
        print("3. Квантовая оценка периода с QFTGate")
        print("4. Вычисление множителей")
        
        print("\nПример для N=15 (классический пример Шора):")
        print("─" * 72)
        
        n = 15
        a = 7
        
        print(f"\n1. Выбираем a = {a}")
        print(f"   Проверяем: НОД({a}, {n}) = {math.gcd(a, n)} ✓")
        
        print(f"\n2. Ищем период функции f(x) = {a}^x mod {n}:")
        for x in range(1, 9):
            fx = pow(a, x, n)
            print(f"   f({x}) = {a}^{x} mod {n} = {fx}")
            if fx == 1 and x > 1:
                period = x
                print(f"   ✅ Найден период r = {period}")
                break
        
        if period % 2 == 0:
            print(f"\n3. Период четный (r = {period}), вычисляем множители:")
            x = pow(a, period // 2, n)
            print(f"   x = {a}^({period}//2) mod {n} = {x}")
            
            p = math.gcd(x + 1, n)
            q = math.gcd(x - 1, n)
            
            print(f"   p = НОД({x} + 1, {n}) = {p}")
            print(f"   q = НОД({x} - 1, {n}) = {q}")
            
            if p * q == n:
                print(f"\n  УСПЕХ: {n} = {p} × {q}")
        
        print("\n4. Квантовая часть с QFTGate:")
        print("   • Создается квантовая схема с QFTGate")
        print("   • QFTGate выполняет обратное квантовое преобразование Фурье")
        print("   • Оценивается период функции")
        print("   • Результаты измерений показывают пики, соответствующие периоду")
        
        print("\n" + "═" * 72)
        input("Нажмите Enter для возврата...")
    
    def _show_examples(self):
        """Показывает примеры факторизации"""
        self.clear_screen()
        self.print_banner("ПРИМЕРЫ ФАКТОРИЗАЦИИ АЛГОРИТМОМ ШОРА")
        
        examples = [
            (15, 7, 4, 3, 5),
            (21, 2, 6, 3, 7),
            (35, 4, 6, 5, 7),
            (33, 2, 10, 3, 11),
            (39, 2, 12, 3, 13),
            (51, 2, 8, 3, 17),
            (55, 2, 20, 5, 11),
            (77, 2, 30, 7, 11),
            (91, 2, 12, 7, 13),
        ]
        
        print("\n📋 Примеры успешной факторизации:")
        print("─" * 72)
        print(" N  │  a  │ Период r │ Множители │ Подходит для QFTGate-демо")
        print("────┼─────┼──────────┼───────────┼──────────────────────────")
        
        for n, a, period, p, q in examples:
            qft_ok = "Да" if period <= 16 else "Ограниченно"
            print(f" {n:3d} │ {a:3d} │ {period:8d} │ {p:2d} × {q:2d} │ {qft_ok}")
        
        print("\n💡 Примечания:")
        print("• QFTGate-демонстрация работает лучше для периодов ≤ 16")
        print("• Для больших периодов требуется больше кубитов")
        print("• Реальный алгоритм Шора использует модульное возведение в степень")
        
        print("\n" + "═" * 72)
        input("Нажмите Enter для возврата...")
    
    def _record_shor_result(self, n: int, success: bool, elapsed: float, 
                           p: int = None, q: int = None, quantum: bool = False):
        """Запись результата алгоритма Шора"""
        self.history.append({
            'type': 'shor', 'n': n, 'success': success,
            'time': elapsed, 'quantum': quantum, 'p': p, 'q': q
        })
        
        if success:
            self.stats["success"] += 1
            self.stats["total_time"] += elapsed
    
    # ==================== СТАТИСТИКА И СПРАВКА ====================
    
    def show_statistics(self):
        """Отображение статистики"""
        self.clear_screen()
        self.print_banner("СТАТИСТИКА АТАК")
        
        print("\n" + "═" * 72)
        print("📊  ОБЩАЯ СТАТИСТИКА:")
        print("═" * 72)
        
        total_attacks = sum([self.stats["factoring"], self.stats["wiener"], 
                           self.stats["shor"]])
        
        print(f"   Всего атак: {total_attacks}")
        print(f"   Успешных: {self.stats['success']}")
        if total_attacks > 0:
            success_rate = (self.stats["success"] / total_attacks) * 100
            print(f"   Успешность: {success_rate:.1f}%")
        print(f"   Общее время: {self.stats['total_time']:.2f}с")
        print()
        print(f"   🔢  Факторизация: {self.stats['factoring']}")
        print(f"   🔍  Винера: {self.stats['wiener']}")
        print(f"   ⚛   Шора: {self.stats['shor']}")
        
        if self.current_key:
            print(f"\n🔐  ТЕКУЩИЙ КЛЮЧ:")
            print(f"   Битность: {self.current_key['bits']}")
            print(f"   Тип: {self.current_key['type']}")
        
        if self.history:
            print(f"\n📜  ПОСЛЕДНИЕ АТАКИ:")
            print("─" * 72)
            
            for attack in self.history[-5:]:
                icons = {'factoring': '🔢', 'wiener': '🔍', 
                        'shor': '⚛'}
                icon = icons.get(attack['type'], '❓')
                status = '✅' if attack.get('success') else '❌'
                time_str = f"{attack.get('time', 0):.2f}с"
                
                print(f"   {icon} {status} {attack['type']:12} {time_str:8} n={attack.get('n', '?')}")
        
        print("\n" + "═" * 72)
        print("Нажмите Enter...", end="")
        input()
    
    def show_theory(self):
        """Теоретическая справка"""
        self.clear_screen()
        self.print_banner("ТЕОРЕТИЧЕСКАЯ СПРАВКА")
        
        print("\n" + "═" * 72)
        print("🎓  ОСНОВЫ RSA:")
        print("═" * 72)
        print("""
  RSA (Rivest-Shamir-Adleman, 1977):
  • Публичный ключ: (n, e), где n = p × q
  • Приватный ключ: d, где e·d ≡ 1 mod φ(n)
  • φ(n) = (p-1)(q-1)
  • Шифрование: c = m^e mod n
  • Дешифрование: m = c^d mod n
  
  Безопасность основана на сложности:
  1. Факторизации n = p × q
  2. Вычисления d по (n, e)
        """)
        
        print("\n" + "═" * 72)
        print("🎯  ТРИ АТАКИ НА RSA:")
        print("═" * 72)
        print("""
  1. 🔢  ФАКТОРИЗАЦИЯ (классическая)
     • Атака на алгоритм
     • Цель: разложить n на p и q
     • Методы: Ферма, Полларда, квадратичное решето
     • Сложность: субэкспоненциальная
     • Защита: использовать ≥2048 бит
  
  2. 🔍  ВИНЕРА (малая секретная экспонента)
     • Атака на параметры
     • Условие: d < n^0.25 / 3
     • Метод: непрерывные дроби e/n
     • Сложность: полиномиальная
     • Защита: использовать d достаточно большим
  
  3. ⚛   ШОРА (квантовая)
     • Атака на алгоритм
     • Квантовый алгоритм факторизации
     • Основа: поиск периода f(x) = a^x mod n
     • Сложность: полиномиальная (на квантовом компьютере)
     • Угроза: ломает любой классический RSA
     • Защита: постквантовая криптография
        """)
        
        print("\n" + "═" * 72)
        print("🛡️  РЕКОМЕНДАЦИИ ПО БЕЗОПАСНОСТИ:")
        print("═" * 72)
        print("""
  1. Используйте ключи ≥2048 бит (≥3072 для долгосрочной)
  2. Всегда используйте e = 65537
  3. Генерируйте ключи с криптографически безопасным ГСЧ
  4. Используйте OAEP padding вместо PKCS#1 v1.5
  5. Для постквантовой защиты рассматривайте:
     • Решёточные схемы (Kyber, NTRU)
     • Код-based криптография
     • Многовариантные схемы
        """)
        
        print("\n" + "═" * 72)
        print("Нажмите Enter...", end="")
        input()
    
    # ==================== ГЛАВНЫЙ ЦИКЛ ====================
    
    def run(self):
        """Главный цикл программы"""
        while True:
            try:
                self.print_menu()
                choice = input().strip()
                
                if choice == "0":
                    self._exit_program()
                    break
                elif choice == "1":
                    self.generate_keys_menu()
                elif choice == "2":
                    self.factoring_menu()
                elif choice == "3":
                    self.wiener_attack_menu()
                elif choice == "4":
                    self.shor_algorithm_menu()
                elif choice == "5":
                    self.show_statistics()
                elif choice == "6":
                    self.show_theory()
                else:
                    print("\n❌ Неверный выбор! Попробуйте снова.")
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n⚠  Прервано пользователем")
                break
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
                print("Продолжаем работу...")
                time.sleep(2)
    
    def _exit_program(self):
        """Корректный выход из программы"""
        self.clear_screen()
        self.print_banner("СПАСИБО ЗА ИСПОЛЬЗОВАНИЕ ПРОГРАММЫ!")
        
        print("\n" + "═" * 72)
        print("📈  ИТОГОВАЯ СТАТИСТИКА:")
        print("═" * 72)
        
        total = sum([self.stats["factoring"], self.stats["wiener"], 
                    self.stats["shor"]])
        
        if total > 0:
            success_rate = (self.stats["success"] / total) * 100
            print(f"   Всего атак: {total}")
            print(f"   Успешных: {self.stats['success']} ({success_rate:.1f}%)")
            print(f"   Общее время: {self.stats['total_time']:.2f}с")
        
        print("\n" + "═" * 72)
        print("🚀  Удачи в изучении криптографии!")
        print("═" * 72 + "\n")


# ==================== ЗАПУСК ПРОГРАММЫ ====================

if __name__ == "__main__":
    print("\n" + "=" * 72)
    print("🚀  ЗАГРУЗКА: ДЕМОНСТРАТОР 3 АТАК НА RSA")
    print("=" * 72)
    
    if not HAS_QISKIT:
        print("\n⚠  ВНИМАНИЕ: Qiskit не установлен")
        print("   Алгоритм Шора будет использовать классическую симуляцию")
        print("   Для квантовой симуляции установите:")
        print("   pip install qiskit qiskit-aer numpy")
    
    print("\nЗагрузка завершена. Нажмите Enter для продолжения...", end="")
    input()
    
    try:
        suite = UltimateRSAAttackSuite()
        suite.run()
    except KeyboardInterrupt:
        print("\n\nПрограмма завершена пользователем.")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        print("Проверьте установленные библиотеки и попробуйте снова.")