package com.project.back.common.domain;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "grape_varieties")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class GrapeVariety {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "wine_id", nullable = false)
    private Long wineId;

    @Column(name = "name", nullable = false, length = 50)
    private String name;

    @Column(name = "percent")
    private Integer percent;
}
