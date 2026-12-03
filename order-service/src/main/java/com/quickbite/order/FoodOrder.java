package com.quickbite.order;

import jakarta.persistence.*;

@Entity
@Table(name = "orders")
public class FoodOrder {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String status;

    protected FoodOrder() {}
}
