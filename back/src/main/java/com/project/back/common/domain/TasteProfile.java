package com.project.back.common.domain;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "taste_profiles")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class TasteProfile {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "wine_id", nullable = false)
    private Wine wine;

    @Column(name = "bold")
    private Integer bold;

    @Column(name = "tannic")
    private Integer tannic;

    @Column(name = "sweet")
    private Integer sweet;

    @Column(name = "acidic")
    private Integer acidic;

    @Column(name = "fizzy")
    private Integer fizzy;
}
