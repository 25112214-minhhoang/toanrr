-- ZipLab v1.0 - Chung minh hinh thuc bang Lean 4 core (Khong dung Mathlib, khong sorry)
-- Khop quy uoc Muc 5.5 & Phu luc B Giao trinh Toan roi rac VJU

inductive CayMa (α : Type) where
  | la (kyTu : α)
  | nut (trai phai : CayMa α)
  deriving Repr, DecidableEq

/-- Chieu cao cua cay ma tien to nhi phan -/
def chieuCao {α : Type} : CayMa α → Nat
  | .la _ => 0
  | .nut l r => 1 + max (chieuCao l) (chieuCao r)

/-- Tong Kraft nhan 2^h: sum_{la x} 2^(h - depth(x)) -/
def tongKraft {α : Type} : Nat → CayMa α → Nat
  | h, .la _ => 2 ^ h
  | 0, .nut _ _ => 0
  | h + 1, .nut l r => tongKraft h l + tongKraft h r

/-- Dinh ly 1 (Kraft - T2):
Moi cay ma tien to nhi phan day du chieu cao <= h deu thoa sum 2^(h - l_i) = 2^h
(tuong duong sum 2^(-l_i) = 1). -/
theorem kraft_cay_nhi_phan {α : Type} (t : CayMa α) :
    ∀ h : Nat, chieuCao t ≤ h → tongKraft h t = 2 ^ h := by
  induction t with
  | la _ =>
    intro h _
    cases h <;> rfl
  | nut l r ihl ihr =>
    intro h hh
    cases h with
    | zero =>
      simp [chieuCao] at hh
    | succ k =>
      have hl : chieuCao l ≤ k := by
        simp only [chieuCao] at hh
        omega
      have hr : chieuCao r ≤ k := by
        simp only [chieuCao] at hh
        omega
      calc
        tongKraft (k + 1) (.nut l r)
            = tongKraft k l + tongKraft k r := rfl
        _ = 2 ^ k + 2 ^ k := by rw [ihl k hl, ihr k hr]
        _ = 2 ^ (k + 1) := by
          rw [Nat.pow_succ]
          omega

/-- Dinh ly 2 (Bo de trao doi Huffman - T1, Dinh ly 5.8):
Neu fx <= fa va dx <= da thi doi cho x (tan so nho) xuong muc sau da
khong lam tang tong do dai co trong so. -/
theorem bo_de_trao_doi_huffman (fx fa dx da : Nat)
    (hf : fx ≤ fa) (hd : dx ≤ da) :
    fx * da + fa * dx ≤ fx * dx + fa * da := by
  have h1 : (fa - fx) * dx ≤ (fa - fx) * da := Nat.mul_le_mul_left (fa - fx) hd
  have h2 : fx * dx + (fa - fx) * dx = fa * dx := by
    rw [← Nat.add_mul, Nat.add_sub_of_le hf]
  have h3 : fx * da + (fa - fx) * da = fa * da := by
    rw [← Nat.add_mul, Nat.add_sub_of_le hf]
  omega
