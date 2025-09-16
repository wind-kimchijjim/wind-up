package com.project.back.common.domain;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "pairings", uniqueConstraints = {
    @UniqueConstraint(columnNames = {"wine_id", "food_id"})
})
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class Pairing {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "wine_id", nullable = false)
    private Long wineId;

    @Column(name = "food_id", nullable = false)
    private Long foodId;
}
