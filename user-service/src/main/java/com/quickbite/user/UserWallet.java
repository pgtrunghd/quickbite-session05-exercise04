package com.quickbite.user;

import jakarta.persistence.*;

@Entity
@Table(name = "user_wallets")
public class UserWallet {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @OneToOne(optional = false)
    @JoinColumn(name = "user_id", nullable = false, unique = true)
    private User user;
    @Column(nullable = false, precision = 19, scale = 2)
    private java.math.BigDecimal balance = java.math.BigDecimal.ZERO;

    protected UserWallet() {}
}
