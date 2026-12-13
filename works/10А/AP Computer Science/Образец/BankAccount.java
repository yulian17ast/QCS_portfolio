// AP CSA — Unit 5: Writing Classes
// Образец задания

public class BankAccount {
    private String owner;
    private double balance;

    public BankAccount(String owner, double startBalance) {
        this.owner = owner;
        this.balance = startBalance;
    }

    public void deposit(double amount) {
        if (amount > 0) {
            balance += amount;
        }
    }

    public boolean withdraw(double amount) {
        if (amount > 0 && amount <= balance) {
            balance -= amount;
            return true;
        }
        return false;
    }

    public double getBalance() {
        return balance;
    }

    public String toString() {
        return owner + ": " + balance;
    }

    public static void main(String[] args) {
        BankAccount acc = new BankAccount("Ilyas", 100.0);
        acc.deposit(50);
        System.out.println(acc.withdraw(500)); // false
        System.out.println(acc.withdraw(30));  // true
        System.out.println(acc);               // Ilyas: 120.0
    }
}
